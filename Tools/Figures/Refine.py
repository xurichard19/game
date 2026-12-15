"""Run in Blender 5.3 from the project root. Builds the second set of figures."""
import sys, random
from pathlib import Path
from math import sin,cos,pi,exp,sqrt
sys.path.insert(0,str(Path(__file__).resolve().parent))
import Characters as c
from Characters import V, np, b, stone, lines, mesh, grid, clip, ball, material
R=random.Random(754)
rand=R.uniform
def smooth(points,steps):
    # Catmull-Rom interpolation through sculpted control sections.
    a=np.array(points); result=[]
    for i in range(len(a)-1):
        p,q,r,s=a[max(i-1,0)],a[i],a[i+1],a[min(i+2,len(a)-1)]
        for u in np.arange(steps)/steps:
            result.append(q+.5*u*((r-p)+u*((2*p-5*q+4*r-s)+u*(3*(q-r)+s-p))))
    return result+[a[-1]]

def wings(side,rage):
    # Sections run from scapula up to the wrist and down the leading edge.
    span=.6 if rage else .39
    def edge(u):
        return np.array([.082+(span-.082)*sin(u*1.48),
            .151+.14*u-.16*u**3,
            (1.096 if rage else 1.24)+(.64 if rage else .264)*sin(u*2.64)-.067*u])
    def end(u):
        return np.array([.154+(span-.028)*u,.29-.14*u,
                         (1.025 if rage else .925)-.393*u**2.6+.019*sin(8*u)])
    def at(u,t):
        return edge(u)*(1-t)+end(u)*t+np.array([.066*sin(t*pi)*u,-.024*sin(t*pi),0])
    c.tube('Carpal ridge',[(side*x,y,z,.036*(1-.74*u)) for u in np.linspace(0,1,41)
                for x,y,z in [edge(u)]],stone,5,.028)
    shafts=[]
    for layer,(count,reach,width) in enumerate([(14,1,.04),(16,.77,.036),(19,.56,.032),(21,.39,.028),(24,.246,.024),(26,.142,.019)]):
        verts=[];faces=[]
        for i in range(count):
            u=clip((i+rand(-.16,.16))/(count-1))
            length=reach*rand(.95,1.042)
            w=width*rand(.88,1.07)
            shaft=[];offset=len(verts)
            for j in range(33):
                t=j/32; v=t*length
                x,y,z=at(u,v)
                x+=.015*sin(pi*t)*sin(i*2)
                y+=.008-.013*layer+.021*exp(-t*11)+.005*t*t+.049*u
                f=1.17*w*(.68+.34*sin(pi*t))*(1-t**4)**.56+.0001
                if j in (22+i%8,16+(i*3)%5):f*=.92
                kx=sin(1.17*u-.57)*(1-t)*.66
                shaft.append((side*x,y-.010*(1-t*t),z,.9*(1-t**2)))
                for k in range(16):
                    a=k*pi/8; r=cos(a);bend=.004*(1-abs(r))
                    verts.append((side*(x+f*r),y-(.0055*sin(a)+bend)*(1-t*t)+.002*r,
                                  z+f*(r*kx-.36*abs(r))))
                    if j:
                        l=offset+16*j+k;n=offset+16*j+(k+1)%16
                        face=(l-16,n-16,n,l)
                        faces.append(face if side>0 else face[::-1])
            shafts.append(shaft)
        mesh('Flight feathers '+str(layer+1),verts,faces,stone,sub=1)
    lines('Vane spines',shafts,.00165,stone)
    # Round overlapping down at the leading edge.
    for i in range(30):
        u=i/30;x,y,z=edge(u)
        o=ball('Coverts',(side*x,y-.046+.018*u,z-.016-.01*sin(7*i)),(.022,.016,.041),stone)
        for p in o.data.vertices:p.co.x*=.022;p.co.y*=.016;p.co.z*=.041
        o.scale=(1,1,1)
        o.rotation_euler.y=side*(1.09-u*1.84)

def curls(parent,male):
    if male:
        return groom(parent)
    crown=ball('Crown',(0,-.046,.054),(.085,.105,.073),stone,parent)
    for v in crown.data.vertices:
        v.co.x*=.085;v.co.y*=.087;v.co.z*=.073
        if v.co.y<-.034:v.co.y+=.044*clip((.038-v.co.z)*15)
    crown.scale=(1,1,1)
    for side in [-1,1]:
        for i in range(20):
            t=i/19;a=.65+t*2.46
            phase=rand(0,5.7);d=rand(.173,.289)
            rows=[];path=[]
            for j in range(57):
                u=j/56;h=min(u/.39,1)*pi/2
                x=.095*sin(a)*sin(h);y=-.051-.107*cos(a)*sin(h)
                z=.126*cos(h)-d*max(0,(u-.39)/.61)
                if i<6:
                    x=(.091+.006*sin(phase))*sin(h)
                    y=-.147+.011*i+.027*sin(h)
                    z+=.012*sin(3*h+.5)-.061*exp(-u*14)-i*.002
                amp=clip(u*8)
                x+=amp*(.012*sin((19+i%6)*u+phase)+.029*clip((u-.41)*2))
                y+=amp*.012*sin(19*u+phase+t*4)
                z+=.009*sin(21*u+phase)*amp
                path.append(V((side*x,y,z)))
            axis=V((0,1,0))
            for j,p in enumerate(path):
                u=j/56
                tangent=(path[min(56,j+1)]-path[max(0,j-1)]).normalized()
                v=tangent.cross(axis).normalized();axis=v.cross(tangent).normalized()
                r=(.014+.003*sin(17*u+phase))*clip(5*(1-u)+.006)*clip(u*14+.025)
                rows.append([p+(axis*cos(a)+v*sin(a))*r*(1+.126*sin(6*a+14*u)+.064*sin(13*a-6*u)) for a in np.arange(36)*pi/18])
            grid('Marble ringlet',rows,stone,parent)
    # Forelocks bend over the temples and split into the longer locks.
    for s in (-1,1):
        for i in range(5):
            path=smooth([(-.013,-.112+.008*i,.072+.007*i),(.002,-.145+.005*i,.063+.008*i),(.03,-.151+.006*i,.056+.007*i),
                (.053,-.142+.009*i,.047+.006*i),(.073,-.119+.01*i,.041+.006*i),
                (.086,-.096+.011*i,.018+.005*i),(.085,-.092+.01*i,-.025),(.108,-.094+.01*i,-.076)],7)
            paths=[]
            for k in range(7):
                paths.append([(s*x,y-.0015*cos(k),z+.0015*k,.93*sin(pi*j/(len(path)-1))**.38) for j,(x,y,z) in enumerate(path)])
            lines('Chiselled parting',paths,.0048,stone,parent)
def groom(parent):
    # Wet clumps break into tapered, irregular strands and loose curls.
    fine=[];grey=[];clump=[]
    for side in (-1,1):
        for i in range(52):
            a=rand(.86,3.18);phase=rand(0,6.28);L=rand(.077,.146)
            path=[]
            for j in range(33):
                t=j/32;h=min(1,t/.56)*pi/2
                fade=clip((t-.34)*2)
                x=.083*sin(h)*sin(a)+fade*(.014*sin(t*19+phase)+.011*fade)
                y=-.046-.108*sin(h)*cos(a)+fade*.013*cos(t*19+phase)
                z=.119*cos(h)-L*max(0,(t-.56)/.44)+fade*.012*sin(t*19+phase)
                path.append((x*side,y,z,clip(4*(1-t))*.85))
            clump.append(path)
            for k in range(11):
                dx,dy,dz=[rand(-.007,.007) for _ in range(3)]
                (grey if k==0 else fine).append([(x+dx+.0013*sin(j*.61+k),y+dy,z+dz,r) for j,(x,y,z,r) in enumerate(path)])
    for i in range(28):
        x=rand(-.051,.051);z=rand(.051,.075)
        for j in range(12):
            p=rand(-.003,.003)
            fine.append([(x*t+p+.009*sin(t*6+i),-.048-.11*sin(t*1.44),.118-(.118-z)*t**2+p,1-t**6) for t in np.linspace(0,1,24)])
    for i in range(1950):
        x=rand(-.036,.036);a=abs(x)/.036;d=rand(.005,.022)
        z=rand(-.101,-.082)+a*.019 if i<1000 else rand(-.054,-.046)-.017*a
        y=-.15+.010*a*a+(.008 if i<1000 else 0)+rand(-.002,.002)
        (fine if i%5 else grey).append([(x,y+.003,z,.9),(x*1.09,y-.003,z-.007,.7),(x*1.17+rand(-.004,.004),y-.004,z-d,.03)])
    lines('Wet hair',clump,.00175,c.hair,parent)
    lines('Hair fibres',fine,.000215,c.hair,parent)
    lines('Silver strands',grey,.00017,c.grey,parent)
original_head=c.head
def face(v,g,male,rage,pos,open_eyes=False):
    original_head(v,g,male,rage,pos)
    o=next(a for a in c.col.objects if a.name.startswith('Visage'))
    if male:
        for pt in o.data.vertices:
            x,y,z=pt.co;q=clip((-y-.07)/.05)
            pt.co.y-=q*.009*exp(-(x/.014)**2-((z+.034)/.02)**2)
            pt.co.y+=q*.006*exp(-((abs(x)-.044)/.016)**2-((z+.052)/.022)**2)
        for side in [-1,1]:
            paths=[]
            for j in range(140):
                t=rand(0,1);x=side*(.009+.047*t);z=.015+.005*sin(t*pi)+rand(-.003,.003)
                y=-.152+.021*t*t
                paths.append([(x,y+.002,z,.84),(x+side*.004,y-.001,z+.003,.67),(x+side*.009,y,z+.002,.05)])
            lines('Brow hairs',paths,.00022,c.hair,o.parent)
        return
    for a in list(c.col.objects):
        if a.name.startswith('Furrow'):b.data.objects.remove(a,do_unlink=True)
    m=stone.copy();m.name='Lament | carved shadows' if rage else 'Benediction | carved shadows'
    o.data.materials[0]=m
    uv=o.data.uv_layers.new(name='Chisel')
    att=o.data.attributes.new('Chisel mask','FLOAT','POINT')
    for i,p in enumerate(o.data.vertices):
        x,y,z=p.co
        q=clip((-y-.064)*24)
        att.data[i].value=(1 if rage else .08)*q*clip((.074-abs(x))*75)*clip((.087-z)*51)*clip((z+.16)*35 if rage else (z+.094)*55)
        if rage:
            p.co.y+=q*(.005*exp(-((abs(x)-.048)/.014)**2-((z+.032)/.018)**2)
                       -.004*exp(-((abs(x)-.031)/.026)**2-((z-.019-.24*(.042-abs(x)))/.011)**2))
            p.co.x*=1-.086*q*exp(-((z+.077)/.046)**2)
        elif not open_eyes:
            p.co.z-=.0067*q*exp(-((z-.004)/.006)**2-((abs(x)-.029)/.016)**4)
    for l in o.data.loops:
        x,y,z=o.data.vertices[l.vertex_index].co
        if rage: X,Y=1600+x*1860,545-z*(1720 if z>0 else 1650)
        else:X,Y=1600+1820*x+852*z,198+814*x-1770*z
        uv.data[l.index].uv=(X/1774,1-Y/887)
    n=m.node_tree.nodes;link=m.node_tree.links.new
    tex=n.new('ShaderNodeTexImage');tex.location=(-920,730)
    tex.image=b.data.images.load(str(c.out/'MarbleAngel-v2.png'),check_existing=True);tex.image.pack()
    bw=n.new('ShaderNodeRGBToBW');bw.location=(-630,730);link(tex.outputs[0],bw.inputs[0])
    mask=n.new('ShaderNodeAttribute');mask.attribute_name='Chisel mask';mask.location=(-630,510)
    ramp=n.new('ShaderNodeValToRGB');ramp.location=(-430,870)
    for el,k,v in zip(ramp.color_ramp.elements,[.04,.55],[.31 if rage else .6,1.12]):
        el.position=k;el.color=(v,v,v,1)
    link(bw.outputs[0],ramp.inputs[0])
    p=n.get('Principled BSDF')
    mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.location=(-115,560)
    link(mask.outputs['Fac'],mix.inputs[0]);link(p.inputs[0].links[0].from_socket,mix.inputs[1]);link(ramp.outputs[0],mix.inputs[2]);link(mix.outputs[0],p.inputs[0])
    relief=n.new('ShaderNodeBump');relief.location=(-100,-440)
    relief.inputs['Distance'].default_value=.003 if rage else .001
    link(mask.outputs['Fac'],relief.inputs['Strength']);link(bw.outputs[0],relief.inputs['Height'])
    link(p.inputs['Normal'].links[0].from_socket,relief.inputs['Normal']);link(relief.outputs[0],p.inputs['Normal'])

def fabric(name,keys,m,folds,depth,hem=0,N=192,drag=0):
    angel=m==stone
    rows=[]
    if name=='Bodice':folds=20
    if name=='Cowl':folds=13;depth=.033
    if name=='Folded hood':depth=.025
    if name=='Gown':folds=25
    if name=='Kirtle':folds=34
    if name=='Girdle':depth*=1.5
    N=max(N,folds*12)
    sections=smooth(keys,12 if angel else 9)
    for j,(z,w,d,x,y) in enumerate(sections):
        row=[];u=j/(len(sections)-1)
        for a in np.arange(N)*2*pi/N:
            pull=sin(3*a+z*5)+.56*sin(7*a+z*8)
            phase=folds*a+1.9*pull+.6*sin(11*a-4*z)+drag*z
            if name=='Bodice':phase+=5*sin(a*2)*u-.8*drag*z
            if name=='Gown':phase+=4*sin(z*3+1.2)*cos(a)+3.4*z
            pinch=.5+.5*sin(9*a+z*6)
            f=1+depth*((.74+.45*pinch)*sin(phase)+.32*sin(2*phase+.7)+.185*sin(phase*3)+.49*sin(12*z+4*a)+.18*sin(36*z+7*a))
            drop=hem*(.43*sin(7*a)+.32*sin(3*a)+.24*sin(23*a)+.12*sin(55*a))*exp(-j*.14)
            if name in ('Cowl','Folded hood'):drop+=.019*sin(a*2+z*27)+.011*cos(3*a+z*11)
            if name=='Girdle':drop+=.008*sin(3*a+z*40)
            if name=='Kirtle':f+=.04*sin(69*z+4*a)*exp(-((z-1.1)/.07)**2)
            row.append((x+w*sin(a)*f,y-d*cos(a)*f,z+drop))
        rows.append(row)
    o=grid(name,rows,m);o.modifiers.new('Facing','SOLIDIFY').thickness=.003
    if name in ('Cowl','Kirtle','Folded hood'):
        fringe=[]
        for x,y,z in rows[0]:
            d=rand(.003,.019)
            fringe.append([(x,y,z,1),(x+.002,y-.002,z-.35*d,.85),(x+rand(-.004,.004),y-.002,z-d,.02)])
        lines('Worn hem',fringe,.00076,m)
    return rows

def finish_angel(rage):
    # An asymmetrical second layer sweeps from the hip across the knees.
    o=next(a for a in c.col.objects if a.name.startswith('Gown'))
    for a in list(c.col.objects):
        if a.name.startswith('Neckline'):b.data.objects.remove(a,do_unlink=True)
    n=300;rows=[]
    for j in range(70):
        u=j/69;row=[]
        for i in range(106):
            a=-1.42+i/105*2.84
            z=.933-.047*rage-u*(.14+.63*(1-i/105)+.14*sin(pi*i/105))
            section=np.interp(z,[.009,.035,.16,.43,.67,.835,.988-.049*rage],[0,12,24,36,48,60,72])
            k=min(71,int(section));idx=round(n*a/(2*pi))%n
            p=o.data.vertices[n*k+idx].co.lerp(o.data.vertices[n*(k+1)+idx].co,section-k)
            d=(.026+.014*sin(26*u+4*a+.68*sin(6*a))+.005*sin(45*u+5*a))*sin(pi*i/105)**.53
            row.append((p.x+sin(a)*d,p.y-cos(a)*d,p.z+.004*sin(4*a+13*u)))
        rows.append(row)
    shawl=grid('Overfold',rows,stone,closed=False)
    shawl.modifiers.new('Return','SOLIDIFY').thickness=.004
    h=.163 if rage else 0
    # Incise folded lines directly into the chest rather than stacking strips.
    top=next(a for a in c.col.objects if a.name.startswith('Bodice'))
    for pt in top.data.vertices:
        x,y,z=pt.co
        w=clip((-y-h-.012)*12)*clip((z-1.15+h)*10)
        z1=z+h-.077*(x/.165)**2
        pt.co.y-=w*(.008*sin(138*z1+sin(22*x))+.006*cos(66*z1+4*x))
        pt.co.z-=.027*w*exp(-(x/.087)**2)
    for side in (-1,1):
        if rage:
            end=V((-.096,-.697,1.081)) if side<0 else V((.401,-.375,.732))
            elbow=V((side*.274,-.49 if side<0 else -.206,1.08 if side<0 else .915))
        else:
            end=V((side*.348,-.244,.982));elbow=V((side*.258,-.057,1.055))
        direction=(end-elbow).normalized()
        c.tube('Turned cuff',[(*(end+direction*t),r) for t,r in [(-.054,.035),(-.035,.047),(-.012,.039),(.005,.034),(.015,.024)]],stone,12,.066)

    for a in c.col.objects:
        if a.name.startswith('Sleeve'):
            for p in a.data.vertices:
                x,y,z=p.co
                p.co.y+=.006*sin(138*z+27*x+22*y)
def tailoring(peek):
    worn=material('Flax stitching',(.21,.129,.079),130)
    for ob in c.col.objects:
        if ob.name.startswith('Boot.'):
            for pt in ob.data.vertices:
                x,y,z=pt.co
                pt.co.z+=.007*sin(x*56+y*31)*clip(z*8)
        if ob.name.startswith('Cowl'):
            for pt in ob.data.vertices:
                pt.co.x*=1.07;pt.co.z-=.016
        if ob.name.startswith('Folded hood'):
            for pt in ob.data.vertices:pt.co.x*=1.07
        if ob.name.startswith('Hazel') or ob.name.startswith('Pupil'):
            ob.location.z+=.0015
    if peek:return
    # Folded purse flap with a worked brass stud and sewn edges.
    rows=[]
    for t in np.linspace(0,1,15):
        rows.append([(-.128+.064*a,-.201-.031*sin(1.5*t)+.016*a*a,
                      .89-.082*t+.029*t*a*a) for a in np.linspace(-1,1,48)])
    flap=grid('Purse flap',rows,c.leather,closed=False)
    flap.modifiers.new('Welt','SOLIDIFY').thickness=.005
    lines('Backstitch',[[rows[-2][i],rows[-2][i+1]] for i in range(1,46,2)],.00083,worn)
    ball('Stud',(-.128,-.238,.826),(.008,.003,.008),c.bronze)
    for height in [1.02,1.041]:
        path=[(.188*sin(a),-.157*cos(a)-.012,height) for a in np.linspace(-1.45,1.45,134)]
        lines('Belt stitch',[[path[i],path[i+1]] for i in range(0,133,2)],.0006,worn)
    for i in range(7):
        z=1.065+i*.039
        ball('Shank button',(0,-.18+.014*abs(i-3)/3,z),(.005,.005,.006),c.bronze)
def build():
    c.hair.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.51
    c.locks=curls;c.wing=wings;c.head=face;c.cloth=fabric
    for rage in (False,True):
        c.angel(rage);finish_angel(rage)
    for peek in (False,True):
        c.watch(peek);tailoring(peek)
    for ob in b.data.objects:
        if ob.type=='CURVE' and ob.data.bevel_depth<.002:
            ob.data.bevel_resolution=0
            ob.data.resolution_u=1
    c.studio('-v2')
if __name__=='__main__':
    build()
