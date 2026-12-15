"""Embedded leather patina and skin detail for Greywater's executioner."""
from math import cos, sin, pi
from random import Random

import bpy
import numpy as np


def _stains():
    """A packed RGB material mask, sampled in metres across the folded leather.

    R is absorption, G is the warmer pigment and B is wear. Painting the bib,
    repair and wrapped skirt in one space keeps narrow runs continuous.
    """
    rng = Random(7816)
    rnd = np.random.default_rng(477)
    width, height = 1024, 1536
    density = width / .8
    z0 = .30
    x = np.arange(width, dtype='f') / density - .40
    z = np.arange(height, dtype='f') / density + z0
    absorb = np.zeros((height,width), dtype='f')
    warmth = np.zeros_like(absorb)
    scuff = np.zeros_like(absorb)

    def noise(step):
        grid = rnd.uniform(-1, 1, (2+height//step,2+width//step)).astype('f')
        i, j = np.arange(width)//step, np.arange(height)//step
        a, b = ((np.arange(n,dtype='f')%step)/step for n in (width,height))
        a, b = a*a*(3-2*a), b*b*(3-2*b)
        cols = (1-a)*grid[:,i] + a*grid[:,i+1]
        return (1-b[:,None])*cols[j] + b[:,None]*cols[j+1]

    # Inhomogeneous absorption breaks up each stamp down to the fibre scale.
    warp_x = .007*noise(31)+.004*noise(12)+.0015*noise(4)
    warp_z = .009*noise(28)+.004*noise(11)+.0016*noise(3)
    pores = rnd.uniform(-1.,1.,absorb.shape).astype('f')
    grain = .39*noise(21)+.28*noise(8)+.21*noise(3)+.12*pores

    def daub(cx, cz, rx, rz, angle, strength, age=.4, wear=False):
        c, s = cos(angle), sin(angle)
        flow = 0. if wear else min(1., min(rx,rz)*90)
        xb = abs(rx*c)+abs(rz*s)+.016*flow+.002
        zb = abs(rz*c)+abs(rx*s)+.016*flow+.002
        sl = (slice(max(0,int((cz-zb-z0)*density)),max(0,int((cz+zb-z0)*density)+1)),
              slice(max(0,int((cx-xb+.4)*density)),max(0,int((cx+xb+.4)*density)+1)))
        X = x[sl[1]][None,:] - cx + warp_x[sl]*flow
        Z = z[sl[0]][:,None] - cz + warp_z[sl]*flow
        r2 = ((X*c+Z*s)/rx)**2 + ((Z*c-X*s)/rz)**2
        opacity = np.clip((1.12-r2+grain[sl]*1.27)*2.4,0,1)*strength
        if wear:
            np.maximum(scuff[sl],opacity,out=scuff[sl])
        else:
            old = absorb[sl]
            np.copyto(warmth[sl], age, where=opacity>old)
            np.maximum(old,opacity,out=old)

    def splash(x, z, radius, angle, density, age):
        # Lobes and radiating flecks, including an irregular, partially dry halo.
        n = rng.randrange(6,13)
        for i in range(n):
            a = i*2*pi/n
            l = radius*rng.uniform(.35,1.05)
            daub(x+l*cos(a),z+l*sin(a),l*rng.uniform(.69,1.5),l*.42,a,
                 rng.uniform(.6,.98),age)
        daub(x,z,radius*.94,radius*.69,angle,.99,age)
        for i in range(density):
            a = angle+rng.gauss(0,1.03) if i%3 else rng.random()*pi*2
            reach = (.45+rng.random()**1.7*5.2)*radius
            rad = .00068+rng.random()**3*min(radius*.32,.009)*(1-.112*reach/radius)
            daub(x+cos(a)*reach,z+sin(a)*reach,rad*rng.uniform(1.,2.5),rad,
                 a,rng.uniform(.54,1.),rng.uniform(.26,.98))

    def run(x, z, length, r, age):
        # Wind a thinning track, interrupting the weaker tails in the leather grain.
        drift = rng.uniform(-.095,.05)
        phase = rng.random()*5
        for t in np.linspace(0,1,max(4,int(length*760))):
            cx = x+drift*length*t+.0017*sin(t*7+phase)+.001*cos(t*19+phase)
            cz = z-t*length
            radius = r*(.76+.2*sin(12*t+phase)-.34*t)
            daub(cx,cz,radius,.0037,0,.9-.17*t,age)
        daub(cx,cz,r*.93,r*1.65,.02,.93,age)

    # Palm-width old wipes. Small gaps let scratched leather show through.
    for x0,z1,x1,z2,n,r,opacity in [
            (-.168,.828,.024,.953,11,.013,.74),(-.207,.823,-.037,.699,7,.009,.56),
            (.052,.985,.212,.867,6,.006,.42),(-.159,1.242,-.063,1.34,6,.009,.62),
            (.079,1.317,.144,1.186,4,.007,.42),(.021,.611,-.129,.687,3,.004,.23)]:
        for i in range(n):
            spread = (i-(n-1)/2)*r*1.07
            for t in np.linspace(rng.random()*.2,.64+.36*rng.random(),25):
                daub(x0+(x1-x0)*t,z1+spread+(z2-z1)*t+.008*sin(5*t+i*.47),
                     r*rng.uniform(.75,2.3),r*rng.uniform(.36,.82),-.52 if z2<z1 else .55,
                     opacity*rng.uniform(.52,1),rng.random()*.45)
    for sx,sz,r,direction,count,age in [
            (-.128,.846,.041,.73,132,.63),(-.046,.892,.035,.52,149,.86),
            (.062,.94,.017,-.06,86,.81),(.177,.855,.026,-.55,114,.47),
            (.12,.716,.019,-1.58,87,.56),(-.191,.673,.009,-1.75,50,.75),
            (-.085,1.309,.032,.53,139,.68),(-.021,1.372,.012,.58,53,.75),
            (.097,1.266,.018,-1.92,85,.64),(.048,1.205,.012,-1.71,62,.78),(.18,1.215,.014,.74,84,.32),(.014,.792,.021,-1.84,87,.41),
            (-.165,1.195,.007,-1.77,44,.56),(.217,.98,.008,.95,36,.52)]:
        splash(sx,sz,r,direction,count,age)
        for j in range(rng.randint(2,5)):
            run(sx+r*rng.uniform(-1.1,1.1),sz+r*rng.uniform(-.5,.55),
                rng.uniform(.027,min(.20,r*5)),rng.uniform(.00155,.0034),age)
    for i in range(810):
        x1 = rng.uniform(-.252,.248)
        z1 = (rng.gauss(.858,.133) if i%3 else rng.gauss(1.283,.104))
        r = .00075+.0043*rng.random()**4
        daub(x1,z1,r,r*rng.uniform(1.,2.35),-.8,rng.uniform(.37,.95),rng.random())
    for i in range(430):
        daub(rng.uniform(-.3,.3),rng.uniform(.38,1.45),rng.uniform(.002,.026),
             rng.uniform(.00032,.0013),rng.gauss(.53,.91),rng.random()**2,wear=True)
    # Repeated wipes catch on the grain. Each finger leaves a different
    # trail that thins from the palm towards the right hip.
    for x0,z1,dx,dz,w,age in [
            (-.12,.788,.177,.106,.009,.50),(.027,1.225,.09,.039,.0068,.39)]:
        for j in range(4):
            start=rng.uniform(.012,.21)
            finish=rng.uniform(.78,1.04)
            for k in range(3):
                u=rng.uniform(-w*.74,w*.74)
                for r in np.linspace(start,finish,76):
                    x1=x0+dx*r+.014*np.sin(pi*r+j*.29)
                    z2=z1+dz*r+(j-1.5)*2.24*w+.010*np.sin(6*r)+u
                    daub(x1,z2,.0085,.0042*(1.2-.54*r),.49,
                         rng.uniform(.39,.94)*(1.-.38*r),age)
    # Cast-off and small runs are visually distinct from the deeper
    # brown areas at the waist which have oxidised over time.
    for x1,z1,r,tilt,age in [
            (-.133,.879,.021,.61,.95),(-.084,.913,.017,.42,.81),
            (.063,.813,.016,-.89,.79),(.12,.973,.009,-1.36,.72),
            (.07,1.301,.019,1.76,.91),(-.119,1.186,.012,-.84,.68)]:
        splash(x1,z1,r,tilt,98,age)
        for j in range(3):
            run(x1+r*(j-1)*rng.uniform(.43,1.3),z1,
                rng.uniform(.044,.179),rng.uniform(.0018,.0036),age)
    for i in range(320):
        x1 = rng.uniform(-.146,.175)
        z1 = rng.uniform(.592,1.44)
        r = .0013+.0047*rng.random()**4
        daub(x1,z1,1.2*r,r*rng.uniform(1.,2.55),.68,
             rng.uniform(.54,1.),rng.uniform(.43,.98))
    mask = np.ones((height,width,4),dtype='f')
    mask[:,:,0] = np.clip(absorb*(1+grain*.35+pores*.069),0,1)
    mask[:,:,1] = np.clip(warmth+grain*.51+pores*.095,0,1)
    mask[:,:,2] = scuff
    image = bpy.data.images.new("Headsman | stained leather • deposit / age / abrasions",
                                width=width,height=height,alpha=False)
    image.colorspace_settings.name='Non-Color'
    image.pixels.foreach_set(mask.ravel())
    image.update()
    image.pack()
    return image


def bloodied(material, mask):
    """Dried stains change colour, gloss and height together, leaving the grain intact."""
    m = material.copy()
    m.name = material.name+' | dried blood'
    # The leather relief stays visible under the absorbed pigment.
    from HeadsmanBody import finish_hide
    finish_hide(m)
    nodes = m.node_tree.nodes
    link = m.node_tree.links.new
    shader = nodes.get('Principled BSDF')
    for n in nodes:
        if n.type in ('OUTPUT_MATERIAL','BSDF_PRINCIPLED'):
            n.location.x += 740

    def node(kind,x,y):
        n=nodes.new('ShaderNode'+kind)
        n.location=(x,y)
        return n

    def mix(a,b,t,x,y):
        n = node('MixRGB',x,y)
        for index,value in enumerate((t,a,b)):
            if isinstance(value,tuple):
                n.inputs[index].default_value=(*value,1.)
            else:
                link(value,n.inputs[index])
        return n.outputs[0]

    local = node('TexCoord',-1050,1110)
    sep = node('SeparateXYZ',-820,1110)
    link(local.outputs['Object'],sep.inputs[0])
    plane = node('CombineXYZ',-635,1110)
    link(sep.outputs['X'],plane.inputs[0])
    link(sep.outputs['Z'],plane.inputs[1])
    mapping = node("VectorMath",-440,1110)
    mapping.operation = 'MULTIPLY_ADD'
    mapping.inputs[1].default_value=(1/.8,1/1.2,0)
    mapping.inputs[2].default_value=(.5,-.25,0)
    link(plane.outputs[0],mapping.inputs[0])
    tex = node('TexImage',-215,1110)
    tex.image=mask
    tex.extension='CLIP'
    link(mapping.outputs[0],tex.inputs[0])
    sep = node('SeparateColor',105,1110)
    link(tex.outputs[0],sep.inputs[0])
    red, age, wear = sep.outputs[:3]
    base = shader.inputs['Base Color'].links[0].from_socket
    leather = mix(base,(.139,.073,.038),wear,137,370)
    # Thick deposits approach black at the edges, while the centre
    # still reflects a small, dark red highlight.
    pigment = mix((.010,.00093,.00068),(.121,.0054,.0028),age,345,900)
    pigment = mix(pigment,base,wear,398,704)
    link(mix(leather,pigment,red,540,524),shader.inputs['Base Color'])
    rough = shader.inputs['Roughness'].links[0].from_socket
    gloss=mix((.66,.66,.66),(.305,.305,.305),age,118,153)
    link(mix(rough,gloss,red,380,114),shader.inputs['Roughness'])
    dried = node('Bump',445,-166)
    dried.inputs['Distance'].default_value=.00041
    dried.inputs['Strength'].default_value=.67
    link(red,dried.inputs['Height'])
    link(shader.inputs['Normal'].links[0].from_socket,dried.inputs['Normal'])
    link(dried.outputs[0],shader.inputs['Normal'])
    return m




def venous_relief(angles, levels, side):
    """Tapered radial offsets and a broad, cool skin tint along the same lines.

    Each row of a path gives the height and the signed angular distance from
    the front of the arm. Tributaries meet the radial and upper-arm trunks.
    """
    theta = side * angles[None,:]
    theta = (theta+np.pi)%(2*np.pi)-np.pi
    z=levels[:,None]
    shape = (len(levels),len(angles))
    bulge = np.zeros(shape)
    blue = np.zeros(shape)

    def draw(path, volume, width, phase):
        zz,aa=np.array(path).T
        a = np.interp(z,zz,aa)
        u = np.clip((z-zz[0])/(zz[-1]-zz[0]),0,1)
        a += (.022*np.sin(137*z+phase) + .008*np.cos(316*z+phase))*np.sin(np.pi*u)
        a += .065*side*np.sin(31*z+.8)+.024*side*np.sin(53*z+2.8)
        taper = np.minimum(1., np.minimum(u,1-u)*5)**.62
        taper *= .91+.088*np.sin(118*z+phase)+.066*np.sin(57*z+phase)
        offset = (theta-a)/(width*(.57+.43*taper))
        raise_mm = volume*taper*np.exp(-offset**2)
        np.maximum(bulge, raise_mm, out=bulge)
        np.maximum(blue,.42*volume*taper*np.exp(-.48*offset**2),out=blue)

    # Cephalic vein, upper radial branch and independently placed small tributaries.
    draw([(1.044,.68),(1.105,.61),(1.144,.488),(1.176,.503),(1.215,.645),
          (1.244,.538),(1.286,.394),(1.338,.24),(1.377,.132),(1.414,.106),
          (1.46,-.051),(1.51,-.215),(1.56,-.334)],2.25,.035,.36)
    draw([(1.262,.47),(1.291,.496),(1.323,.657),(1.364,.77),(1.413,1.09)],1.44,.031,1.2)
    draw([(1.303,.319),(1.319,.125),(1.333,.011),(1.351,-.126),
          (1.386,-.205),(1.405,-.342)],1.5,.029,2.8)
    draw([(1.04,-.377),(1.088,-.293),(1.114,-.31),(1.147,-.416),
          (1.202,-.471),(1.24,-.646),(1.277,-.72)],1.88,.035,.6)
    draw([(1.128,.56),(1.157,.407),(1.188,.16),(1.197,-.013),
          (1.217,-.242),(1.229,-.499),(1.249,-.653)],1.93,.036,2.)
    draw([(1.05,-.076),(1.12,-.033),(1.167,.065),(1.188,.159),(1.204,.25)],1.71,.031,1.24)
    draw([(1.061,.908),(1.118,.85),(1.142,.88),(1.186,1.01),
          (1.207,1.143),(1.23,1.156)],1.51,.032,.78)
    if side>0:
        draw([(1.043,1.47),(1.102,1.22),(1.144,1.16),(1.177,.979)],1.43,.037,1.87)
    else:
        draw([(1.104,-.745),(1.137,-.733),(1.155,-.584),(1.182,-.451)],1.24,.029,1.37)
    return bulge*.000885, blue

def cloth_weave(material):
    """Faded wool with crossing, slightly distorted warp and weft."""
    nodes = material.node_tree.nodes
    link = material.node_tree.links.new
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Sheen Weight"].default_value=.086
    bsdf.inputs["Sheen Tint"].default_value=(.281,.059,.028,1.)
    coord=nodes.new("ShaderNodeTexCoord")
    coord.location=(-1160,-920)
    weave=nodes.new("ShaderNodeMixRGB")
    weave.location=(-551,-936)
    weave.blend_type="MULTIPLY"
    weave.inputs[0].default_value=.76
    for i,axis in enumerate(('X','Z')):
        n=nodes.new("ShaderNodeTexWave")
        n.location=(-915,-796-i*371)
        n.bands_direction=axis
        n.inputs["Scale"].default_value=198+19*i
        n.inputs["Distortion"].default_value=5
        n.inputs["Detail Scale"].default_value=29
        link(coord.outputs['Object'],n.inputs['Vector'])
        link(n.outputs['Fac'],weave.inputs[1+i])
    relief=nodes.new("ShaderNodeBump")
    relief.location=(-210,-872)
    relief.inputs["Strength"].default_value=.44
    relief.inputs["Distance"].default_value=.00032
    link(weave.outputs[0],relief.inputs['Height'])
    link(bsdf.inputs["Normal"].links[0].from_socket,relief.inputs['Normal'])
    link(relief.outputs[0],bsdf.inputs["Normal"])
