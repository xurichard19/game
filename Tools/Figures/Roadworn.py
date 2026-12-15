"""A second finish for the knight. Run on Regalia.blend from the project root."""
import bpy as b,sys
from pathlib import Path
from math import pi, sin, cos
from mathutils import Vector as V
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
out=Path.cwd()/'docs/design/characters'
sc=b.context.scene
knight=b.data.objects['I   Knight']
preview='--preview' in sys.argv
rng=np.random.default_rng(421036)

def scoring():
    # Planar wear atlas in the standing figure's metric frame.
    # Red is cut depth, green the lip and blue the rubbed patch.
    w,h=2048,4096
    a=np.zeros((h,w,4),np.float32);a[:,:,3]=1.
    def mark(x,z,theta,length,r,depth,wipe=0):
        x+=.5;z+=.046
        dx,dz=cos(theta),sin(theta)
        extent=r*4
        u,v=max(0,int(w*(x-length*abs(dx)*.5-extent))),max(0,int(w*(z-length*abs(dz)*.5-extent)))
        U,W=min(w,int(w*(x+length*abs(dx)*.5+extent))+1),min(h,int(w*(z+length*abs(dz)*.5+extent))+1)
        if u>=U or v>=W:return
        j,i=np.ogrid[v:W,u:U]
        X=(i+.5)/w-x;Z=(j+.5)/w-z
        along=(dx*X+dz*Z)*2/length
        f=dz*X-dx*Z
        phase=rng.uniform(-pi,pi)
        f+=r*(.32*np.sin(4*along+phase)+.075*np.sin(31*along+phase)+.054*np.cos(75*along))
        power=np.maximum(0,1-along**2)**.56
        width=(r*power*(.9+.135*np.sin(12*along+phase))+.000104)
        d=abs(f)/width
        cut=np.exp(-2.7*d**2)*power*depth
        silver=np.exp(-4*(d-1.2)**2)*power*depth
        blur=np.exp(-.24*d*d)*power*wipe
        buf=a[v:W,u:U]
        for k,p in enumerate((cut,silver,blur)):
            np.maximum(buf[:,:,k],p,out=buf[:,:,k])
    old=[(.085,1.34,.75,.157),(.053,1.797,-.87,.104),(-.083,1.66,.81,.067),
         (-.254,1.499,.66,.127),(.319,1.493,.59,.084),(-.074,1.194,-.93,.095),
         (.311,1.157,-.69,.063),(-.32,1.058,.24,.061),(.116,.976,.47,.084),
         (.155,.552,-.92,.094),(-.137,.736,.42,.073),(-.173,.345,.67,.118),
         (-.005,1.425,-.52,.079),(-.132,1.356,-.88,.089)]
    for x,z,theta,length in old:
        mark(x,z,theta,length,.00162,.97,.72)
        mark(x,z,theta+.018,length*.81,.0055,.13,.49)
        for i in range(13):
            off=rng.normal(0,.0061)
            mark(x+sin(theta)*off,z-cos(theta)*off,theta+rng.normal(0,.064),length*rng.uniform(.23,1.24),
                 rng.uniform(.00014,.00081),rng.uniform(.21,.92),rng.uniform(.02,.38))
    for i in range(674):
        x,z,t=rng.uniform(-.392,.392),rng.uniform(.046,1.885),rng.uniform(-pi,pi)
        for _ in range(rng.integers(1,6)):
            mark(x+rng.normal(0,.006),z+rng.normal(0,.004),t+rng.normal(0,.16),rng.uniform(.011,.105),
                 rng.uniform(.00014,.00068),rng.uniform(.19,.85),rng.uniform(.04,.44))
    im=b.data.images.new('Steel | gouges and rubbed edges',width=w,height=h,alpha=False,is_data=True)
    im.pixels.foreach_set(a.ravel());im.update();im.pack()
    return im

def patina(atlas):
    # One material group for the entire harness. Coordinates stay attached to
    # the knight when its root moves. Metal, leather and wool share the mud line.
    ng=b.data.node_groups.new('Greywater | mud, oxide and abrasion','ShaderNodeTree')
    for direction,fields in [('INPUT',['Colour','Roughness','Metal','Normal']),('OUTPUT',['Colour','Roughness','Metal','Normal'])]:
        for name in fields:
            kind={'Colour':'Color','Normal':'Vector'}.get(name,'Float')
            ng.interface.new_socket(name=name,in_out=direction,socket_type='NodeSocket'+kind)
    nodes=ng.nodes;link=ng.links.new
    def node(k,x,y):
        n=nodes.new(k);n.location=(x,y);return n
    def feed(t,v):
        if isinstance(v,(int,float,tuple)):t.default_value=v
        else:link(v,t)
    def op(mode,a,d,x,y):
        n=node('ShaderNodeMath',x,y);n.operation=mode
        feed(n.inputs[0],a);feed(n.inputs[1],d);return n.outputs[0]
    def mix(a,d,f,x,y):
        n=node('ShaderNodeMixRGB',x,y)
        for i,k in enumerate((f,a,d)):feed(n.inputs[i],k)
        return n.outputs[0]
    def ramp(f,keys,x,y):
        n=node('ShaderNodeValToRGB',x,y);r=n.color_ramp
        link(f,n.inputs[0])
        r.elements.remove(r.elements[1])
        for i,(k,v) in enumerate(keys):
            e=r.elements.new(k) if i else r.elements[0]
            if type(v)!=tuple:v=(v,v,v)
            e.position=k;e.color=(*v,1)
        return n.outputs[0]
    def scale(p,k,x,y):
        n=node('ShaderNodeVectorMath',x,y);n.operation='MULTIPLY'
        link(p,n.inputs[0]);n.inputs[1].default_value=k;return n.outputs[0]
    def noise(v,freq,x,y,detail=5):
        n=node('ShaderNodeTexNoise',x,y);link(v,n.inputs['Vector'])
        n.inputs['Scale'].default_value=freq;n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.67
        return n.outputs[0]
    surf=node('NodeGroupInput',-1200,1480).outputs
    result=node('NodeGroupOutput',2300,1320)
    tex=node('ShaderNodeTexCoord',-3270,570);tex.object=knight
    pos=tex.outputs['Object']
    axes=node('ShaderNodeSeparateXYZ',-3020,-730);link(pos,axes.inputs[0])
    xyz=node('ShaderNodeCombineXYZ',-2310,-720)
    x=op('ADD',axes.outputs[0],.5,-2800,-673)
    z=op('ADD',axes.outputs[2],.046,-2790,-944)
    y=op('MULTIPLY',z,.5,-2530,-980)
    link(x,xyz.inputs[0]);link(y,xyz.inputs[1])
    mask=node('ShaderNodeTexImage',-2040,-752);mask.image=atlas
    link(xyz.outputs[0],mask.inputs['Vector'])
    ch=node('ShaderNodeSeparateColor',-1680,-763);link(mask.outputs[0],ch.inputs[0])
    coarse=noise(pos,7.9,-2920,1940,7)
    flake=noise(pos,67,-2940,1410,7)
    grit=noise(pos,352,-2940,1010,3)
    drip=noise(scale(pos,(1,1,.16),-3130,416),106,-2870,456)
    # Break up oxide islands with granular spots and fine vertical run-off.
    clouds=mix(mix(coarse,flake,.31,-2560,1967),drip,.19,-2220,1918)
    dirt=mix(clouds,grit,.24,-1940,1830)
    ao=node('ShaderNodeAmbientOcclusion',-2580,1433)
    ao.inputs['Distance'].default_value=.047;ao.samples=5
    groove=ramp(ao.outputs['AO'],[(.21,.98),(.69,.67),(.93,0)],-2088,1320)
    corrosion=ramp(dirt,[(.34,1),(.422,.95),(.459,.56),(.507,.06),(.56,.0)],-1501,1967)
    pits=ramp(grit,[(.219,.98),(.319,.91),(.395,0)],-1550,945)
    amount=op('MAXIMUM',corrosion,op('MAXIMUM',pits,groove,-1208,932),-941,1864)
    oxide=ramp(flake,[(.29,(.018,.011,.008)),(.466,(.048,.024,.014)),(.588,(.132,.053,.021)),(.736,(.065,.047,.029))],-1004,2218)
    exposed=op('MULTIPLY',ch.outputs[1],surf['Metal'],-740,-674)
    cut=op('MULTIPLY',ch.outputs[0],surf['Metal'],-740,-926)
    rubbed=op('MULTIPLY',ch.outputs[2],surf['Metal'],-746,-1208)
    metal=op('SUBTRACT',1.,op('MULTIPLY',amount,.849,-520,1660),-307,1632)
    metal=op('MULTIPLY',surf['Metal'],metal,7,1626)
    exposed=op('MAXIMUM',exposed,rubbed,-501,-757)
    shiny=op('MULTIPLY',exposed,ramp(grit,[(.29,.1),(.575,1.)],-548,-1403),-216,-880)
    colour=mix(surf['Colour'],oxide,amount,-291,2228)
    colour=mix(colour,(.64,.62,.57,1),shiny,10,2110)
    colour=mix(colour,(.014,.01,.006,1),cut,392,2084)
    rough=mix(surf['Roughness'],(.81,.81,.81,1),amount,-280,1220)
    rough=mix(rough,(.239,.239,.239,1),shiny,12,1198)
    metal=op('MAXIMUM',shiny,metal,328,1640)
    # Mud follows ground height with an uneven splash line up to the knees.
    high=op('MULTIPLY',axes.outputs[2],.346,-2005,30)
    specks=mix(mix(coarse,flake,.33,-2228,538),grit,.235,-2025,428)
    fog=op('SUBTRACT',specks,high,-1600,368)
    mud=ramp(fog,[(.332,0),(.418,.12),(.463,.66),(.508,1)],-1245,352)
    clay=ramp(mix(flake,grit,.38,-1432,-85),[(.23,(.017,.009,.003)),(.404,(.026,.014,.007)),(.56,(.079,.045,.023)),(.74,(.198,.123,.063))],-1089,-216)
    colour=mix(colour,clay,mud,1040,2049)
    rough=mix(rough,(.874,.874,.874,1),mud,1040,1356)
    metal=op('MULTIPLY',metal,op('SUBTRACT',1.,mud,680,1340),1040,1711)
    def bump(n,dist,strength,feed,normal):
        q=node('ShaderNodeBump',n,-219)
        q.inputs['Distance'].default_value=dist;q.inputs['Strength'].default_value=strength
        link(feed,q.inputs['Height']);link(normal,q.inputs['Normal']);return q.outputs[0]
    raised=op('MULTIPLY',amount,grit,-138,481)
    damage=op('SUBTRACT',op('MULTIPLY',shiny,.41,168,-691),cut,376,-691)
    clump=op('MULTIPLY',mud,grit,629,369)
    nor=bump(187,.00075,.61,raised,surf['Normal'])
    nor=bump(672,.00151,.85,damage,nor)
    nor=bump(1221,.00187,.85,clump,nor)
    for i,k in enumerate((colour,rough,metal,nor)):link(k,result.inputs[i])
    return ng


def weather():
    from Battered import batter
    from Splatter import clods
    batter(knight)
    group=patina(scoring())
    weathered={}
    for o in knight.children_recursive:
        if o.type not in {'MESH','CURVE'}:continue
        for slot in o.material_slots:
            orig=slot.material
            if not orig or orig.name=='Absolute shadow':continue
            if orig not in weathered:
                m=orig.copy();m.name='Worn | '+orig.name
                weathered[orig]=m
                t=m.node_tree;p=t.nodes['Principled BSDF']
                wrapper=t.nodes.new('ShaderNodeGroup')
                wrapper.node_tree=group;wrapper.location=(408,98)
                p.location=(681,125);t.nodes['Material Output'].location.x=1031
                for i,key in enumerate(('Base Color','Roughness','Metallic','Normal')):
                    inp=p.inputs[key]
                    if inp.links:t.links.new(inp.links[0].from_socket,wrapper.inputs[i])
                    else:wrapper.inputs[i].default_value=inp.default_value
                    t.links.new(wrapper.outputs[i],inp)
            slot.material=weathered[orig]
    earth=b.data.materials.new('Clay | crusts')
    earth.diffuse_color=(.093,.051,.027,1)
    t=earth.node_tree;p=t.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=.854
    n=t.nodes.new('ShaderNodeTexNoise');n.location=(-716,333);n.inputs['Scale'].default_value=490
    coord=t.nodes.new('ShaderNodeTexCoord');coord.location=(-967,224)
    t.links.new(coord.outputs['Object'],n.inputs['Vector'])
    r=t.nodes.new('ShaderNodeValToRGB');r.location=(-451,288)
    r.color_ramp.elements[0].color=(.026,.013,.007,1);r.color_ramp.elements[0].position=.336
    r.color_ramp.elements[1].color=(.157,.093,.047,1);r.color_ramp.elements[1].position=.679
    t.links.new(n.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],p.inputs[0])
    bump=t.nodes.new('ShaderNodeBump');bump.location=(-380,-46)
    bump.inputs['Distance'].default_value=.0018
    t.links.new(n.outputs[0],bump.inputs['Height']);t.links.new(bump.outputs[0],p.inputs['Normal'])
    clods(knight,earth)

def show():
    sc.cycles.samples=5 if preview else 28
    sc.cycles.device='CPU'
    sc.render.use_persistent_data=True
    sc.render.filepath='//Roadworn.png'
    b.context.preferences.filepaths.save_version=0
    focus=b.data.objects['Knight']
    full=focus.copy();full.data=full.data.copy();full.name=full.data.name='Field plate'
    sc.collection.objects.link(full)
    full.location=(-.23,-5.54,1.327)
    full.rotation_euler=(V((-.51,-.027,.946))-full.location).to_track_quat('-Z','Y').to_euler()
    full.data.lens=97
    if not preview:
        b.ops.wm.save_as_mainfile(filepath=str(out/'Roadworn.blend'),compress=True)
    base=Path.cwd()/'Saved' if preview else out
    for cam,name,w,h in [(focus,'Knight-worn',1504,1692),(full,'Field-plate',1160,2048),
                        (b.data.objects['Regalia'],'Roadworn',2080,1920)]:
        b.data.collections['II   Sorcerer'].hide_render=(cam==full)
        sc.camera=cam
        sc.render.filepath=str(base/(name+'.png'))
        sc.render.resolution_x=w;sc.render.resolution_y=h
        sc.render.resolution_percentage=50 if preview else 100
        b.ops.render.render(write_still=True)
        if preview and name=='Field-plate':break

if __name__=='__main__':
    weather()
    show()

