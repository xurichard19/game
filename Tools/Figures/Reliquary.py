"""The Last Regent. Burnt gold, platinum and the remains of a court harness.

The root is the common frame for deformation, stains and the armourer's
scratch atlas. Nothing projects into the empty opening of the helmet.
"""
from math import sin,cos,tau,pi
from random import Random
import bpy
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree


def _plate(a,name,body,rich,light,warm,rough,scale):
    """Split the rubbed gilt from the exposed platinum ground.
    The packed steel map still supplies the deep scoring, seam dirt and mud."""
    m=bpy.data.materials.new('Hollow • '+name)
    m.diffuse_color=(*rich,1.)
    t=m.node_tree
    link=t.links.new
    bs=t.nodes['Principled BSDF']
    bs.location=(1210,180)
    t.nodes['Material Output'].location=(1510,180)

    def node(kind,x,y):
        n=t.nodes.new('ShaderNode'+kind)
        n.location=x,y
        return n
    def wire(dst,v):
        if isinstance(v,(tuple,float,int)): dst.default_value=v
        else:link(v,dst)
    def mix(l,r,f,x,y):
        n=node('MixRGB',x,y)
        for dst,v in zip(n.inputs,(f,l,r)):wire(dst,v)
        return n.outputs[0]
    def ramp(value,stops,x,y):
        n=node('ValToRGB',x,y)
        link(value,n.inputs[0])
        r=n.color_ramp.elements
        r.remove(r[1])
        for i,(pos,col) in enumerate(stops):
            s=r.new(pos) if i else r[0]
            s.position=pos
            s.color=(*col,1.) if isinstance(col,tuple) else (col,col,col,1.)
        return n.outputs[0]
    def noise(space,rate,details,x,y):
        n=node('TexNoise',x,y)
        link(space,n.inputs[0])
        n.inputs['Scale'].default_value=rate
        n.inputs['Detail'].default_value=details
        n.inputs['Roughness'].default_value=.68
        return n.outputs[0]
    tex=node('TexCoord',-2280,250)
    tex.object=a.root
    pos=tex.outputs['Object']
    grain=node('VectorMath',-2070,-736)
    grain.operation='MULTIPLY'
    link(pos,grain.inputs[0])
    grain.inputs[1].default_value=(.87,.96,.17)
    rain=noise(grain.outputs[0],116.,4.7,-1840,-686)
    pools=noise(pos,scale,5.9,-1830,431)
    flakes=noise(pos,103.,5.4,-1820,62)
    grit=noise(pos,532.,2.4,-1830,-289)
    surf=mix(mix(pools,flakes,.376,-1560,555),rain,.205,-1320,448)
    corrosion=mix(surf,grit,.135,-1110,376)
    layer=ramp(corrosion,[
        (.264,(.024,.018,.013)),(.389,(.052,.042,.032)),
        (.412,body),(.437,light),(.451,warm),(.477,body),
        (.492,rich),(.573,rich),(.628,light),(.739,warm)],-750,695)
    dust=ramp(grit,[(.238,.88),(.334,.41),(.406,0.)],-1180,-40)
    base=mix(layer,(.03,.017,.009,1),dust,-290,420)
    matte=ramp(corrosion,[(.302,.72),(.396,.567),(.438,.321),(.47,.453),
                           (.582,rough),(.62,.277),(.665,.375)],-413,-33)
    pock=ramp(corrosion,[(.268,.12),(.414,.27),(.443,.49),(.459,.7),
                          (.494,.934),(.532,.945)],-692,-271)
    pits=ramp(grit,[(.203,0),(.342,.17),(.395,.69),(.613,.893)],-1104,-501)
    def bump(x,y,h,d,s,existing=None):
        n=node('Bump',x,y)
        n.inputs['Distance'].default_value=d
        n.inputs['Strength'].default_value=s
        link(h,n.inputs['Height'])
        if existing:link(existing,n.inputs['Normal'])
        return n.outputs[0]
    normal=bump(-707,-629,pits,.00051,.5)
    normal=bump(-208,-480,pock,.00074,.38,normal)
    normal=bump(65,-481,pools,.0028,.52,normal)
    # Black brittle deposits, formed under the returns of each plate.
    margin=node('Attribute',-1210,1120)
    margin.attribute_name='Scoured margins'
    def op(kind,s,r,x,y):
        n=node('Math',x,y)
        n.operation=kind
        wire(n.inputs[0],s)
        wire(n.inputs[1],r)
        return n.outputs[0]
    edge=op('MULTIPLY',margin.outputs['Fac'],.238,-954,1196)
    broken=op('SUBTRACT',mix(corrosion,flakes,.419,-728,1037),edge,-498,1163)
    residue=ramp(broken,[(.194,.94),(.369,.948),(.438,.226),(.459,0.)],-254,1037)
    dusting=ramp(flakes,[(.218,(.010,.008,.006)),(.442,(.048,.033,.019)),
                         (.612,(.026,.027,.025)),(.843,(.099,.062,.027))],-271,1379)
    base=mix(base,dusting,residue,111,731)
    matte=mix(matte,(.737,.737,.737,1),residue,97,294)
    normal=bump(319,-379,residue,.00113,.733,normal)
    patina=node('Group',589,192)
    patina.node_tree=next(k.node_tree for k in a.steel.node_tree.nodes if k.type=='GROUP')
    for n,v in [('Colour',base),('Metal',.92),('Roughness',matte),('Normal',normal)]:
        wire(patina.inputs[n],v)
        link(patina.outputs[n],bs.inputs[{'Colour':'Base Color','Metal':'Metallic'}.get(n,n)])
    return m


def _regalia(a):
    platinum=_plate(a,'Platinum • old field',(.212,.218,.228),(.445,.472,.497),
                     (.816,.819,.798),(.431,.342,.222),.326,13.6)
    gold=_plate(a,'Gold • fire rubbed',(.291,.121,.031),(.713,.398,.103),
                     (.831,.792,.676),(.381,.207,.064),.353,16.7)
    trim=_plate(a,'Gold • chased arris',(.55,.236,.054),(.953,.619,.217),
                       (.936,.818,.683),(.563,.323,.093),.247,29.1)
    silver=_plate(a,'Platinum • rubbed edge',(.351,.313,.277),(.819,.816,.751),
                     (.864,.892,.934),(.494,.391,.308),.242,28.7)
    for ob in a.collection.objects:
        if ob.type not in ('MESH','CURVE'):continue
        name=ob.name.replace('Hollow • ','')
        mat=ob.active_material
        if not mat:continue
        if mat==a.steel:
            gilt=name.startswith(('Fluted shoulder vault','Poleyn | knee','Gauntlet | cuff',
                                  'Knee cop','Couter | fan','Fluted plackart','Bevor lame',
                                  'Visor • pierced face','Skull • low comb','Temple • plated cheek',
                                  'Visor • axle band','Sabatons | toe','Gauntlet | metacarpal'))
            ob.active_material=gold if gilt else platinum
        elif mat==a.pale:
            cool=name.startswith(('Visor arris','Crest rim','Gadling rim','Rolled shoulder vault',
                          'Folded edge','Temple • hammered','Couter | fan','Gauntlet | cuff',
                          'Gauntlet | metacarpal','Poleyn | knee','Bevor roll'))
            ob.active_material=silver if cool else trim
        elif mat==a.bronze or 'Antique latten' in mat.name:
            ob.active_material=trim
        elif mat==a.silver:
            ob.active_material=silver
    a.gold,a.platinum,a.trim,a.burnished=gold,platinum,trim,silver


# Each blow has an independent azimuth, footprint and depressed centre.
# Transfer the soft folds onto the backing plate, rims and attached rivets.
# x, y, z and all displacements are measured in local millimetres.
_IMPRESSIONS=(
    (185,-122,1605, .53,49,21,35,(-2,13,-4)),
    (231,-113,1623, -.57,27,18,34,(-6,8,-6)),
    (132,-103,1521, 1.32,29,14,28,(2,8,0)),
    (264,-85,1522, .65,57,22,43,(-8,9,-1)),
    (217,-119,1454,-.97,39,18,32,(-2,7,1)),
    (-271,-91,1447,-.59,43,18,27,(5,9,3)),
    (67,-152,1472,.81,48,16,43,(-4,9,2)),
    (22,-169,1426,.61,63,19,39,(-2,10,1)),
    (-94,-151,1336,-.96,54,25,41,(1,13,-3)),
    (62,-149,1269,-.53,34,17,32,(-3,9,0)),
    (3,-151,1572,-.51,39,11,32,(1,6,1)),
    (-306,-105,1087,-.98,54,17,41,(4,9,-2)),
    (-337,-85,1216,.5,29,21,28,(5,8,3)),
    (-321,-155,966,-.29,36,14,37,(4,8,1)),
    (321,-168,1195,.95,41,22,43,(-5,6,-3)),
    (-173,-186,936,-.45,43,22,31,(4,9,2)),
    (113,-167,924,.812,39,12,39,(-4,11,1)),
    (169,-91,503,-.96,45,18,42,(-2,8,0)),
    (-159,-171,567,.77,42,19,32,(2,13,-2)),
    (-174,-134,384,-.85,50,16,41,(2,11,1)),
    (-159,-126,264,.105,36,14,31,(-2,8,0)),
    (204,-51,351,1.1,34,13,41,(-2,9,3)),
    (173,-69,232,.67,53,16,44,(-4,7,0)),
    (-142,-241,53,.65,32,22,51,(2,0,-6)),
)
_BASCINET=(
    (48,-178,136,-.68,39,11,34,(-3,9,-2)),
    (72,-122,165,-1.1,34,16,46,(-9,3,-4)),
    (-92,-121,133,.85,27,16,23,(5,8,-3)),
    (-58,-126,-94,-.88,33,15,44,(2,6,-1)),
    (116,-55,19,-.68,11,29,46,(-6,3,0)),
    (55,-146,-136,.8,32,11,29,(-3,6,2)),
    (23,126,115,-.31,41,16,42,(-2,-9,-2)),
)


def _dent(a):
    bpy.context.view_layer.update()
    inv=a.root.matrix_world.inverted()
    for ob in a.collection.objects:
        if ob.type not in ('MESH','CURVE'): continue
        helm=ob.parent!=a.root
        mat=ob.active_material
        if mat in (a.cloth,a.thread,a.ash,a.linen,a.mail,a.void):continue
        if ob.data.users>1:ob.data=ob.data.copy()
        parent=ob.parent.matrix_world.inverted() if helm else inv
        m=np.array(parent@ob.matrix_world)
        m1=np.linalg.inv(m)
        dim=3 if ob.type=='MESH' else 4
        blocks=[ob.data.vertices] if dim==3 else [s.points for s in ob.data.splines]
        ptr=0
        co=np.empty((sum(map(len,blocks)),dim),'f')
        for vertices in blocks:
            vertices.foreach_get('co',co[ptr:ptr+len(vertices)].ravel())
            ptr+=len(vertices)
        p=(co[:,:3]@m[:3,:3].T+m[:3,3])*1000
        lo,hi=np.min(p,0),np.max(p,0)
        q=p.copy()
        for x,y,z,az,u,v,d,travel in (_BASCINET if helm else _IMPRESSIONS):
            if (x+2*u+2*v<lo[0] or x-2*u-2*v>hi[0] or y+2*d<lo[1] or y-2*d>hi[1]
                    or z+2*u+2*v<lo[2] or z-2*u-2*v>hi[2]):continue
            dx,dy,dz=p.T-np.array([x,y,z])[:,None]
            s=(cos(az)*dx+sin(az)*dz)/u
            t=(cos(az)*dz-sin(az)*dx)/v
            r=s*s+t*t
            damage=(1.-.57*r)*np.exp(-r-(dy/d)**2)
            q+=np.array(travel)*damage[:,None]
        co[:,:3]=(q*.001)@m1[:3,:3].T+m1[:3,3]
        ptr=0
        for vertices in blocks:
            vertices.foreach_set('co',co[ptr:ptr+len(vertices)].ravel())
            ptr+=len(vertices)
        if dim==3:ob.data.update()


def weather(model):
    _regalia(model)
    _dent(model)
    for ob in model.collection.objects:
        if ob.type=='MESH' and ob.active_material in (model.gold,model.platinum):_margin(ob)
    _tracery(model)
    _scoring(model)
    from HollowBreaches import tear
    tear(model)

def _points(ob):
    points=np.empty((len(ob.data.vertices),3),'f')
    ob.data.vertices.foreach_get('co',points.ravel())
    m=np.array(ob.parent.matrix_world.inverted()@ob.matrix_world)
    return points@m[:3,:3].T+m[:3,3]


def _tracery(a):
    """Crown-leaf engraving surviving in short islands along the rims.
    Sample the original plate grids *after* the metal has been pushed in.
    A thin dark rebate and one raised edge keep the incision readable."""
    rng=Random(6106)
    for ob in list(a.collection.objects):
        if ob.type!='MESH':continue
        key=ob.name.split('.')[0].replace('Hollow • ','')
        if key=='Fluted shoulder vault':
            width,closed=190,True
            n,base,span=28,.085,.128
            if _points(ob)[:,0].mean()<0.:continue
        elif key=='Fluted plackart':
            width,closed=225,False
            n,base,span=22,.923,-.142
        elif key=='Gorget' and _points(ob)[:,2].mean()<1.591:
            width,closed=152,True
            n,base,span=36,.27,.475
        elif key=='Fluted skull':
            width,closed=192,True
            n,base,span=24,.084,.175
        elif key=='Tasset':
            width,closed=109,False
            n,base,span=10,.152,.304
        else:continue
        grid=_points(ob).reshape(-1,width,3)
        def seat(u,v):
            x=(u%1)*width if closed else min(.999999,max(0,u))*(width-1)
            y=v*(len(grid)-1)
            i,j=int(x),int(y)
            k=(i+1)%width
            lo=grid[j,i]+(grid[j,k]-grid[j,i])*(x-i)
            hi=grid[j+1,i]+(grid[j+1,k]-grid[j+1,i])*(x-i)
            return lo+(hi-lo)*(y-j)
        a.parent=ob.parent
        substrate,wire,leaves,pins=[],[],[],[]
        for i in range(n):
            if rng.random()<.075:continue
            mid=(i+.5)/n
            # The chest has longer pointed lobes echoing its rolled crest.
            for side in (-1,1):
                if rng.random()>.989:continue
                def curl(t,f=0):
                    du=side*(.386*sin(t*pi)**.764*(1.17-.71*t)+f)
                    return seat(mid+du/n,base+span*(t+.029*sin(2*pi*t)))
                length=12 if rng.random()<.89 else rng.randint(4,10)
                substrate.append([curl(j/12) for j in range(length+1)])
                wire.append([curl(j/12,.053) for j in range(1,length+1)])
                if rng.random()>.2:
                    leaves.append([seat(mid+side*(.116*sin(pi*t)+.18)*sin(t*pi)/n,
                                        base+span*(.073+.512*t)) for t in np.linspace(.0,1.,10)])
                if key=='Fluted shoulder vault':
                    # Creased fold of a rising leaf climbing each rib.
                    if i%2 and length>9:
                        substrate.append([seat(mid+side*sin(pi*j/23)*.393/n,
                                                base+span*(.9+1.66*j/23)) for j in range(24)])
                        wire.append([seat(mid+side*(sin(pi*j/23)*.393+.077)/n,
                                                base+span*(.9+1.66*j/23)) for j in range(24)])
            if i%2 and rng.random()<.6:pins.append(seat(mid,base+.604*span))
        width=.00078 if key=='Fluted shoulder vault' else .000654
        if key=='Tasset':width=.00063
        rim=a.trim if ob.active_material==a.platinum else a.burnished
        a.wire('Intaglio • leaf hollow',substrate,a.soot,width*.83)
        a.wire('Intaglio • turned edge',wire,rim,width*.812)
        a.wire('Intaglio • tongue',leaves,rim,width*.796)
        if pins:a.studs('Intaglio • setting',pins,width*1.82,rim)
    a.parent=a.root


def _scoring(a):
    """Deep scores have a rolled lip on one side and bare metal in the cut.
    The cast is against the damaged plate itself, so a score stops at a slot."""
    rng=Random(806)
    # Start and end points in the parent coordinates of each shell.
    cuts={
        'Visor • pierced face':[((.018,-.209,.182),(.086,-.156,.057),.0021),
                               ((-.131,-.087,.059),(-.061,-.189,.168),.00115)],
        'Fluted skull':[((.013,-.033,.214),(.072,-.135,.113),.0023),
                        ((-.058,-.122,.161),(-.118,-.034,.112),.00121)],
        'Temple • plated cheek':[((.129,-.043,.047),(.069,-.134,-.076),.0013),
                                 ((-.081,-.122,-.04),(-.111,-.065,.031),.0014)],
        'Fluted shoulder vault':[((.131,-.072,1.639),(.268,-.205,1.528),.00251),
                                 ((.227,-.197,1.645),(.26,-.145,1.513),.00119),
                                 ((.254,-.134,1.547),(.311,.026,1.624),.00183)],
        'Gorget':[((.086,-.187,1.634),(.003,-.236,1.481),.00194)],
        'Globe breast and back':[((.143,-.152,1.548),(-.01,-.235,1.398),.00251),
                                   ((-.14,-.217,1.489),(-.081,-.235,1.391),.00162)],
        'Fluted plackart':[((-.04,-.265,1.378),(-.124,-.162,1.245),.00276),
                            ((-.112,-.244,1.226),(-.041,-.244,1.19),.00121),
                            ((.064,-.246,1.294),(.117,-.184,1.343),.00143)],
        'Pauldron lame':[((.243,-.192,1.496),(.145,-.13,1.395),.00224),
                          ((-.212,-.186,1.51),(-.302,-.142,1.4),.00173)],
        'Tasset':[((-.235,-.161,.901),(-.136,-.243,1.024),.00221),
                   ((.029,-.229,1.039),(.127,-.218,.84),.0016)],
        'Vambrace':[((-.337,-.185,1.167),(-.256,-.149,1.064),.00167)],
        'Greave':[((-.199,-.143,.313),(-.09,-.204,.461),.00196),
                  ((.236,-.13,.227),(.164,-.157,.301),.00135)],
        'Poleyn | knee':[((.114,-.135,.562),(.221,-.197,.54),.0018),
                         ((-.219,-.163,.512),(-.083,-.209,.628),.00276)]
    }
    for ob in list(a.collection.objects):
        key=ob.name.split('.')[0].replace('Hollow • ','')
        if key not in cuts:continue
        p=_points(ob)
        tree=BVHTree.FromPolygons(p,[f.vertices[:] for f in ob.data.polygons])
        lo,hi=p.min(0),p.max(0)
        deep,edge,trails=[],[],[]
        for origin,end,w in cuts[key]:
            start,finish=V(origin),V(end)
            if any(min(start[i],finish[i])>hi[i]+.035 or max(start[i],finish[i])<lo[i]-.035 for i in (0,2)):continue
            tangent=(finish-start).normalized()
            side=V((tangent.z,0,-tangent.x)).normalized()
            for k in range(7):
                drift=rng.uniform(-.012,.012) if k else 0
                step=rng.uniform(-.008,.008) if k else 0
                stop=rng.uniform(.572,1.) if k else 1.
                t0=rng.uniform(.0,.273) if k else .0
                path,lift=[],[]
                phase=rng.random()*tau
                def emit():
                    if len(path)>2:
                        (trails if k else deep).append(path.copy())
                        if not k:edge.append(lift.copy())
                    path.clear()
                    lift.clear()
                for j in range(72):
                    t=j/71
                    if t<t0 or t>stop:continue
                    x=start.lerp(finish,t)+side*(drift+step*t+w*(.46*sin(8*t+phase)+rng.uniform(-.226,.226)))
                    loc,n,idx,d=tree.find_nearest(x)
                    if not loc or d>.129 or abs(loc.z-x.z)>.047 or loc.x*x.x<-.001:
                        emit()
                        continue
                    if path and (loc-V(path[-1][:3])).length>.007:
                        emit()
                    r=(.246+.754*sin(pi*(t-t0)/(stop-t0))**.48)*rng.uniform(.717,1.17)
                    if path and (loc-V(path[-1][:3])).length<.00065:continue
                    path.append((*loc,r*w/.002))
                    lip=loc+side*(1.006*w*r)
                    other=tree.find_nearest(lip)[0]
                    lift.append((*other,r*r))
                emit()
        a.parent=ob.parent
        for paths,name,finish,width in ((deep,'Gouges • deep',a.soot,.00169),
                                        (edge,'Gouges • rolled lip',a.burnished,.00098),
                                        (trails,'Gouges • drag',a.inlay,.000342)):
            if not paths:continue
            o=a.wire(name,[[p[:3] for p in path] for path in paths],finish,width)
            o.data.bevel_resolution=0
            for spline,pts in zip(o.data.splines,paths):
                spline.points.foreach_set('radius',[p[3] for p in pts])
    a.parent=a.root


def _margin(ob):
    """Measure the band abutting each cut edge, including the visor vents."""
    me=ob.data
    edges=np.zeros((len(me.edges),2),'i')
    me.edges.foreach_get('vertices',edges.ravel())
    idx=np.empty(len(me.loops),'i')
    me.loops.foreach_get('edge_index',idx)
    border=edges[np.bincount(idx,minlength=len(edges))==1]
    if not len(border):return
    p=_points(ob)
    i,j=edges.T
    cost=np.linalg.norm(p[i]-p[j],axis=1)
    distance=np.full(len(me.vertices),.031)
    distance[border.ravel()]=0.
    for _ in range(10):
        di,dj=distance[i]+cost,distance[j]+cost
        np.minimum.at(distance,j,di)
        np.minimum.at(distance,i,dj)
    extent=.0157 if 'Visor •' not in ob.name else .0067
    mask=np.clip(1.-distance/extent,0.,1.)**.85
    a=me.attributes.new('Scoured margins','FLOAT','POINT')
    a.data.foreach_set('value',mask.astype('f'))
