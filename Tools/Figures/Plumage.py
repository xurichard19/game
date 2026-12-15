"""Sculpted marble flight feathers, laid out in local metres about the figure."""
import random
from math import pi, sin, cos, exp, sqrt
import Characters as c
from mathutils import Vector as V

def _curve(p, t):
    a,b,d,e=p
    u=1-t
    return a*(u*u*u)+b*(3*t*u*u)+d*(3*t*t*u)+e*(t*t*t)

def _net(*points):
    return tuple(V(p) for p in points)

def _carving():
    """The barb lines are cut at an angle to the shaft and follow each vane."""
    m=c.stone.copy()
    m.name='Carrara | chisel strokes'
    n=m.node_tree.nodes
    link=m.node_tree.links.new
    p=n.get('Principled BSDF')
    def node(kind,x,y):
        a=n.new(kind)
        a.location=(x,y)
        return a
    att=node('ShaderNodeAttribute',-1170,-635);att.attribute_name='Chisel phase'
    wave=node('ShaderNodeMath',-930,-630);wave.operation='SINE'
    link(att.outputs['Fac'],wave.inputs[0])
    fall=node('ShaderNodeMapRange',-715,-630)
    link(wave.outputs[0],fall.inputs[0])
    for val,port in zip([-.97,.0,0,1],list(fall.inputs)[1:5]):
        port.default_value=val
    bump=node('ShaderNodeBump',-115,-590)
    bump.inputs['Strength'].default_value=.26
    bump.inputs['Distance'].default_value=.00084
    link(fall.outputs[0],bump.inputs['Height'])
    if p.inputs['Normal'].is_linked:link(p.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    link(bump.outputs[0],p.inputs['Normal'])
    return m

class _Row:
    # Negative Y faces the nave. The slightly hollow vane rolls up at the shaft.
    section=[(-1,0),(-.85,.36),(-.62,.49),(-.29,.60),(-.13,.66),(-.071,.77),
             (-.039,.99),(0,1.16),(.039,.99),(.071,.77),(.13,.66),(.32,.60),
             (.62,.48),(.88,.34),(1,0),(.77,-.40),(.30,-.60),(0,-.83),
             (-.30,-.60),(-.77,-.40)]
    def __init__(self,side,rng):
        self.side=side
        self.rng=rng
        self.verts=[];self.faces=[];self.phase=[]

    def carve(self,points,w,flight=False,tuft=False,roll=0):
        count=len(points)
        k=len(self.section)
        length=0
        start=len(self.verts)
        blade=self.rng.uniform(.85,1.12)
        beam=self.rng.uniform(.36,.51) if tuft else self.rng.uniform(.21,.31)
        count_nick=3 if flight else 1
        # Long vanes have the odd interrupted, chipped edge.
        cuts=[(self.rng.uniform(.42,.92),self.rng.choice([-1,1]),self.rng.uniform(.08,.27)) for _ in range(count_nick)]
        freq=self.rng.uniform(182,257)*2*pi
        for j,p in enumerate(points):
            t=j/(count-1)
            if j: length+=(p-points[j-1]).length
            d=points[min(j+1,count-1)]-points[max(0,j-1)]
            lateral=V((-d.z,0,d.x)).normalized()
            if flight:
                f=(.60+.28*sin(pi*t)+.18*t)*max(.0002,1-t**4.0)**.63
            else:
                f=(.57+.56*sin(pi*t*.82))*max(.0002,1-t**3.65)**(.53 if not tuft else .4)
            root=sqrt(max(.0001,1-(max(0,1-t/.34))**1.8))
            rad=w*f*root
            # Turn the folded shoulders and lay the outer blades like roof tiles.
            tilt=roll+.15*sin(t*3+blade)
            H=w*beam*max(.0001,1-t**2)**.59*root
            for i,(r,h) in enumerate(self.section):
                shape=1
                for loc,s,size in cuts:
                    if r*s>0:shape-=size*r*r*exp(-((t-loc-.07*(abs(r)-1))/.022)**2)
                u=r*rad*(blade if r<0 else 1)*shape
                v=p+lateral*u
                v.y+=u*tilt-H*h+abs(u)*.073
                self.verts.append((v.x*self.side,v.y,v.z))
                self.phase.append((length-(abs(u)*(.58+.64*t)+.15*u*u/w))*freq)
                if j:
                    a=start+j*k+i;b=start+j*k+(i+1)%k
                    f0=(a-k,b-k,b,a)
                    self.faces.append(f0 if self.side==-1 else f0[::-1])
        e=len(self.verts)
        self.faces.extend([tuple(range(start+k-1,start-1,-1))[::-self.side],tuple(range(e-k,e))[::-self.side]])

    def place(self,title,m):
        ob=c.mesh(title,self.verts,self.faces,m)
        att=ob.data.attributes.new('Chisel phase','FLOAT','POINT')
        att.data.foreach_set('value',self.phase)
        return ob

def wings(side,rage):
    rng=random.Random(850+int(rage)*74+side)
    rand=rng.uniform
    wingmat=_carving()
    # The inner and outer profiles meet at the carpal joint. The primary tips
    # descend as the wings open, while the secondaries curve back towards the ribs.
    if rage:
        inner=_net((.155,.121,1.637),(.128,.178,1.502),(.152,.250,1.292),(.253,.291,1.145))
        outer=_net((.177,.135,1.703),(.362,.113,1.783),(.594,.023,1.105),(.552,-.060,.534))
        tip=_net((.213,.124,1.688),(.471,.044,1.576),(.594,-.008,.974),(.551,-.022,.534))
        shoulder=_net((.086,-.109,1.095),(.178,.02,1.27),(.029,.127,1.618),(.195,.13,1.667))
    else:
        inner=_net((.173,.160,1.410),(.165,.242,1.312),(.130,.276,1.120),(.112,.280,.840))
        outer=_net((.182,.158,1.404),(.342,.09,1.345),(.380,.070,.805),(.272,.130,.425))
        tip=_net((.213,.145,1.390),(.384,.073,1.26),(.377,.079,.704),(.269,.160,.437))
        shoulder=_net((.075,.056,1.223),(.112,.138,1.300),(.123,.16,1.401),(.195,.171,1.403))

    def patch(u,t):
        a,b=_curve(inner,t),_curve(outer,t)
        v=a*(1-u)+b*u
        v.z+=(.178 if rage else .092)*sin(pi*u)*t
        v.y+=(.019 if rage else .051)*sin(pi*u)*t
        return v

    # The rib curves continuously up from the scapula. The volume underneath
    # the plumage is carried only to the base of the flight feathers.
    rib=_Row(side,rng)
    rib.carve([_curve(shoulder,i/31) for i in range(32)],.064,tuft=True)
    rib.place('Humerus',wingmat)
    rownames=['Primaries','Greater coverts','Median coverts','Lesser coverts','Alula']
    layers=[(12,.248,1,.041),(13,.179,.753,.039),(14,.112,.543,.035),
            (13,.056,.376,.032),(10,.014,.198,.027)]
    for layer,(amount,root,end,width) in enumerate(layers):
        row=_Row(side,rng)
        amount=amount if rage else amount-3
        for i in range(amount):
            u=(i+rand(-.12,.12))/(amount-1)
            u=max(0,min(.99,u))
            a=root+rand(-.009,.009)
            b=end*rand(.971,1.024) + .011*sin(11*u)
            n=43 if layer==0 else 29 if layer<3 else 21
            pts=[]
            lean=rand(-.030,.026)
            for j in range(n):
                t=j/(n-1)
                p=patch(u+.062*(1-t)*sin(pi*u),a+(b-a)*t)
                p.y+=.003-layer*.026+.016*exp(-t*10)-.011*sin(pi*t)+.013*u-.018*t
                p.x+=lean*sin(pi*t)
                pts.append(p)
            row.carve(pts,width*rand(.90,1.12)*(1 if rage else .897),flight=layer<2,tuft=layer>2,roll=.27)
        row.place(rownames[layer],wingmat)
    # Secondary row curling down the outer rim, with the last primaries
    # silhouetted against the floor. Each extends out of the arch in a fan.
    row=_Row(side,rng)
    for i in range(10,-1,-1):
        a=i/10
        left=.013+.62*a
        right=.158+.822*a
        pts=[]
        for j in range(29):
            t=j/28
            v=_curve(tip,left+(right-left)*t)
            v.x+=.016*sin(pi*t)-.007-.083*(1-a)*(1-t)
            v.y+=-.045+.022*exp(-t*11)-.024*sin(pi*t)+.021*a
            pts.append(v)
        row.carve(pts,(.031-.005*a)*rand(.88,1.06),flight=True,roll=-.18)
    row.place('Leading remiges',wingmat)
    # The wrist feathers echo the curve of the primaries at a shallower angle.
    row=_Row(side,rng)
    for band in range(2):
        for i in range(11,-1,-1):
            a=max(.0,(i+rand(-.09,.09))/11)
            left=.012+(.455-.118*band)*a
            right=.147+(.55-.15*band)*a**1.07+.009*band+rand(-.015,.015)
            pts=[]
            for j in range(23):
                u=j/22
                q=_curve(tip,left+(right-left)*u)
                q.x+=(.000-.028*band)+u*(.058-.031*a)-.047*exp(-u*6)
                q.y-=.059+.026*band+.027*sin(u*pi*.7)
                pts.append(q)
            row.carve(pts,rand(.018,.025),tuft=False,roll=-.19)
    row.place('Wing margin',wingmat)
    # Soft short down along the inside bend and the rounded leading edge.
    row=_Row(side,rng)
    n=15 if rage else 9
    for band in range(3):
        for i in range(n):
            t=(i+rand(-.26,.26)+.36*band)/n
            p=_curve(shoulder,1-.82*t)
            v=_curve(shoulder,max(0,1-.82*t-.077))
            p.y-=.011*band+.021
            v.y-=.015*band+.036
            p.x+=.023*(band-1)+rand(-.008,.008)
            v.x+=.043*(band-1)+rand(-.005,.016)
            p.z+=.013+rand(-.007,.007)
            v.z-=rand(.001,.016)
            row.carve([p.lerp(v,j/15)+V((0,-.014*sin(j*pi/15),0)) for j in range(16)],rand(.019,.024),tuft=True,roll=-.07)
    row.place('Scapular plumage',wingmat)
    # a fan of small feathers over the wrist
    row=_Row(side,rng)
    for band in range(2):
        for i in range(11):
            u=i/10
            p=patch(u,.01+band*.029)
            v=patch(u,.116+.014*band+u*.083)
            p.x+=.044*u-.008
            p.z+=.016+.012*sin(pi*u)
            p.y-=.036+band*.010
            v.y-=.093+band*.015
            row.carve([p.lerp(v,j/15)+V((0,-.029*sin(j*pi/15),0)) for j in range(16)],rand(.018,.026),tuft=True,roll=-.08)
    row.place('Down',wingmat)
    edge=_Row(side,rng)
    for i in range(7):
        u=i/6
        path=_net((.157,.114,1.649),(.145+u*.049,.091,1.729),
                  (.233+u*.046,.055,1.726-.011*u),(.256+u*.057,.016,1.632+.048*u))
        pts=[]
        for j in range(26):
            v=_curve(path,j/25)
            v.y+=.045*u
            if not rage:v.z-=.307;v.x-=.036
            pts.append(v)
        edge.carve(pts,.019,roll=-.26)
    edge.place('Mantle crest',wingmat)

    # The back of each wing carries rounded mantle feathers. Their shafts fan
    # towards the wing tip, following the opposite camber of the dorsal surface.
    row=_Row(side,rng)
    for band in range(3):
        for i in range(13):
            u=i/12
            low=.105-.043*band
            high=(.64-.168*band)*rand(.92,1.02)
            pts=[]
            for j in range(22):
                t=j/21
                p=patch(u,low+(high-low)*t)
                p.x-=.019*sin(pi*t)
                p.y+=.025+.024*band+.043*u+.011*sin(pi*t)-.019*exp(-t*8)
                pts.append(p)
            row.carve(pts,rand(.028,.034),tuft=True,roll=.22)
    for band in range(3):
        for i in range(n):
            t=(i+rand(-.2,.2)+.29*band)/n
            p=_curve(shoulder,1-.84*t)
            v=_curve(shoulder,max(0,1-.84*t-.18))
            p.y+=.030-.009*abs(band-1)
            v.y+=.062-.011*abs(band-1)
            p.x+=.022*(band-1)
            v.x+=.045*(band-1)+rand(-.006,.016)
            p.z+=.017
            row.carve([p.lerp(v,j/15)+V((0,.015*sin(j*pi/15),0)) for j in range(16)],rand(.022,.028),tuft=True,roll=-.07)
    row.place('Mantle plumage',wingmat)
