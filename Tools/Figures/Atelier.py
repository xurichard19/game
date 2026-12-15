"""Surface studies for Greywater. Use true metric coordinates on every part."""
import Characters as c

def surface(name, colour, rough, metal=0., weave=0., bump=.00034):
    m=c.b.data.materials.new(name)
    m.diffuse_color=(*colour,1)
    tree=m.node_tree
    n=tree.nodes;link=tree.links.new
    p=n.get('Principled BSDF')
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=rough
    if weave:
        p.inputs['Sheen Weight'].default_value=weave
        p.inputs['Sheen Roughness'].default_value=.68
        p.inputs['Sheen Tint'].default_value=(*(x**.32 for x in colour),1)
    def node(kind,x,y):
        o=n.new('ShaderNode'+kind);o.location=(x,y);return o
    pos=node('NewGeometry',-1400,210).outputs['Position']
    def noise(vec,freq,x,y):
        t=node('TexNoise',x,y)
        link(vec,t.inputs['Vector']);t.inputs['Scale'].default_value=freq
        t.inputs['Detail'].default_value=5
        return t.outputs[0]
    def scale(vec,fac,x,y):
        t=node('VectorMath',x,y);t.operation='MULTIPLY';t.inputs[1].default_value=fac
        link(vec,t.inputs[0]);return t.outputs[0]
    def ramp(f,stops,x,y):
        t=node('ValToRGB',x,y);r=t.color_ramp
        r.elements.remove(r.elements[1])
        for i,(a,col) in enumerate(stops):
            e=r.elements.new(a) if i else r.elements[0]
            e.position=a;e.color=(*col,1)
        link(f,t.inputs[0]);return t.outputs[0]
    def mix(a,b,f,x,y):
        t=node('MixRGB',x,y);t.blend_type='MULTIPLY'
        t.inputs[0].default_value=f;link(a,t.inputs[1]);link(b,t.inputs[2]);return t.outputs[0]
    mottling=noise(pos,26,-1140,320)
    grain=noise(pos,535,-1150,-41)
    anis=noise(scale(pos,(.033,1,.84),-1210,-470),711,-950,-489)
    rgb=ramp(mottling,[(.28,tuple(k*.32 for k in colour)),(.46,tuple(k*.86 for k in colour)),(.7,tuple(k*1.23 for k in colour))],-874,441)
    pits=ramp(grain,[(.18,(.08,.06,.04)),(.317,(.55,.43,.39)),(.42,(1,1,1))],-860,134)
    scuffs=ramp(anis,[(.314,(.24,.19,.16)),(.398,(.94,.94,.94)),(.695,(1.1,1.1,1.1))],-656,-431)
    albedo=mix(mix(rgb,pits,.72,-536,308),scuffs,.49,-312,322)
    r=ramp(mottling,[(.24,(rough+.24,)*3),(.45,(rough+.016,)*3),(.69,(rough-.06,)*3)],-541,611)
    height=mix(grain,scuffs,.8,-403,-206)
    if metal>.8:
        # Tiny interrupted score lines in the polish, much duller in the pits.
        cell=node('TexVoronoi',-1110,1050);cell.feature='DISTANCE_TO_EDGE'
        cell.inputs['Scale'].default_value=35
        link(pos,cell.inputs['Vector'])
        cuts=ramp(cell.outputs['Distance'],[(.001,(.025,)*3),(.008,(1,)*3)],-859,1000)
        wear=ramp(noise(pos,98,-1100,1405),[(.419,(1,)*3),(.52,(0,)*3)],-847,1380)
        def scratches(socket,f,y):
            v=node('MixRGB',-534,y);link(wear,v.inputs[0])
            v.inputs[1].default_value=(1,1,1,1);link(cuts,v.inputs[2])
            return mix(socket,v.outputs[0],f,-293,y)
        height=scratches(height,.95,934)
        albedo=scratches(albedo,.81,1273)
        r=mix(r,pits,.16,-286,622)
    if weave:
        # Yarn relief is much finer than the broad, undulating folds.
        fibre=noise(scale(pos,(1.,1.,.071),-1410,-866),1190,-1173,-867)
        yarn=ramp(fibre,[(.331,(.1,)*3),(.63,(1.,)*3)],-915,-824)
        height=mix(height,yarn,.83,-596,-761)
        albedo=mix(albedo,yarn,.43,-304,-777)
    occlusion=node('AmbientOcclusion',-93,856)
    occlusion.samples=3;occlusion.inputs['Distance'].default_value=.037
    link(mix(albedo,occlusion.outputs['Color'],.58,140,584),p.inputs['Base Color'])
    link(r,p.inputs['Roughness'])
    p.location.x=393
    n['Material Output'].location.x=748
    b=node('Bump',-164,-244);link(height,b.inputs['Height'])
    b.inputs['Distance'].default_value=bump
    b.inputs['Strength'].default_value=.37 if weave else .22
    link(b.outputs[0],p.inputs['Normal'])
    return m

steel=surface('Hammered steel',(.335,.359,.371),.355,.96,bump=.000162)
edge=surface('Burnished arris',(.56,.577,.586),.224,.96,bump=.000044)
iron=surface('Blued iron',(.089,.108,.131),.365,.9,bump=.00019)
brass=surface('Antique latten',(.53,.29,.085),.347,.92,bump=.00017)
mail=surface('Riveted mail',(.15,.16,.167),.409,.94,bump=.00032)
leather=surface('Cordovan',(.088,.036,.015),.473,.06,bump=.00071)
cloth=surface('Peat gambeson',(.019,.015,.014),.792,0,.22)
oxblood=surface('Madder wool',(.168,.011,.009),.698,0,.27)
purple=surface('Logwood velvet',(.049,.0084,.082),.773,0,.19,.00055)
plum=surface('Damson',(.025,.0047,.037),.84,0,.18,.00047)
brocade=surface('Aubergine damask',(.098,.024,.111),.7,0,.19,.00057)

