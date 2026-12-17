"""Export the six High Wynd poses as independent BTK3 models. No scene edits are saved."""
from pathlib import Path
import bpy as b
import numpy as np
from math import pi,sin,cos,sqrt
import struct,sys,time
ROOT=Path.cwd()
FOLDER=ROOT/'docs/design/characters'
WORK=ROOT/'Saved/Dev/Workshop'
WORK.mkdir(parents=True,exist_ok=True)
NAMES=['ValeKnight','ValeSorcerer','ValeBenediction','ValeLament','ValeWatchman','ValeWatcher']
DYES={
    'Hammered steel':(1,(.34,.36,.38)), 'Burnished arris':(2,(.49,.51,.54)),
    'Riveted mail':(3,(.112,.117,.125)), 'Blued iron':(3,(.068,.078,.094)),
    'Antique latten':(4,(.435,.23,.066)), 'Dull gilding':(4,(.284,.134,.044)),
    'Absolute shadow':(5,(.0007,.0004,.001)), 'Ash shroud':(5,(.005,.003,.008)),
    'Madder wool':(6,(.147,.012,.007)),
    'Carrara':(7,(.63,.596,.545)), 'Ink | pooled tears':(8,(.002,.001,.002)),
    'Watchman | facial colour':(9,(.33,.165,.114)), 'Skin':(10,(.33,.165,.114)),
    'Ash and parchment':(10,(.138,.098,.06)), 'Clay | crusts':(11,(.068,.037,.018)),
    'Bell metal':(4,(.36,.226,.122)), 'Sclera':(13,(.45,.418,.37)),
    'Aged enamel':(13,(.57,.52,.446)), 'Window reflection':(13,(.85,.85,.88)),
    'Wet russet':(6,(.077,.032,.021)), 'Oxblood':(6,(.078,.014,.009)),
    'Woad and peat':(6,(.034,.035,.044)), 'Wet charcoal':(6,(.027,.026,.031)),
    'Cordovan':(14,(.079,.031,.014)), 'Hide':(14,(.086,.045,.028))
}

def surface(m):
    name=m.name.split('.')[0].removeprefix('Worn | ')
    if name.startswith(('Benediction','Carrara')):name='Carrara'
    # Keep the dye swatches from the Blender scene. The high bit marks
    # the embroidered cuff, hem and braid that collect additional mud.
    if name in ('Damson','Logwood velvet','Aubergine damask'):
        return (31 if name=='Aubergine damask' else 15,m.diffuse_color[:3])
    if name in ('Chestnut','Strays'):return (12,m.diffuse_color[:3])
    return DYES.get(name,(0,m.diffuse_color[:3]))

def exposure(v,f):
    # Rasterise points and triangle centres from a Fibonacci sphere of directions.
    # Count near occluders in a 12 cm neighbourhood. The ID lives in UV1.x.
    cen=v[f].mean(1)
    samples=np.concatenate((v,cen))
    totals=np.zeros(len(v),'f')
    for j in range(24):
        z=(2*j+1)/24-1
        s,c=sin(j*2.39996),cos(j*2.39996); r=sqrt(1.-z*z)
        q=samples@np.array([[c,-s,0],[s*z,c*z,-r],[s*r,c*r,z]],'f').T
        xy=np.floor((q[:,:2]-q[:,:2].min(0))*97).astype('i')
        ids=xy[:,0]+(xy[:,0].max()+1)*xy[:,1]
        top=np.full(ids.max()+1,-10,'f');np.maximum.at(top,ids,q[:,2])
        reach=top[ids[:len(v)]]-q[:len(v),2]
        totals+=np.clip((reach-.004)*150,0,1)*np.clip((.123-reach)*15,0,1)
    return np.clip(1.-totals*.057,.26,1)

def simplify(col):
    for o in col.objects:
        if o.type not in ('CURVE','MESH') or o.hide_render:continue
        if o.type=='CURVE':
            o.data.bevel_resolution=0;o.data.resolution_u=1
            if o.name.startswith(('Hair fibres','Silver strands')):
                # Retain the swept fringe. Wider locks stand in for the
                # subpixel fibres removed along the sides of the head.
                o.data.bevel_depth*=2.15
                for i,sp in enumerate(list(o.data.splines)):
                    step=3 if len(sp.points)==24 else 7
                    if i%step:o.data.splines.remove(sp)
            continue
        m=o.data
        for mod in list(o.modifiers):
            if mod.type=='SOLIDIFY' and o.name.startswith('Rain cape'):continue
            if mod.type in ('SOLIDIFY','BEVEL','DISPLACE') and len(m.polygons)>40:
                o.modifiers.remove(mod)
            elif mod.type=='SUBSURF':mod.levels=1 if o.name.startswith(('Reaching fingers','Open palm','Visage','Withered hand','Invocation')) and len(m.polygons)<6000 else 0
            elif mod.type=='BEVEL':mod.segments=1
        n=len(m.polygons)
        if n<65:continue
        ratio=.166 if n>1600 else .25 if n>350 else .39
        for key,factor in [('Linked mail',.117),('Visage',.30),('Primaries',.21),('Ink |',.27),
                           ('Greywater | clay',.15),('Hair',.26),('Teeth',.45)]:
            if o.name.startswith(key):ratio=factor
        mod=o.modifiers.new('Street study','DECIMATE');mod.ratio=ratio
        mod.use_collapse_triangulate=True

def bake(col,name):
    started=time.perf_counter()
    simplify(col)
    g=b.context.evaluated_depsgraph_get()
    root=next(o for o in col.objects if not o.parent)
    inv=root.matrix_world.inverted()
    verts=[];faces=[];codes=[];colours=[];coords=[];offset=0
    for o in col.objects:
        if o.type not in ('CURVE','MESH') or o.hide_render:continue
        # The portrait sculpt includes a studio wall for the doorway pose.
        # Keep the entire actor visible in front of the actual Wynd houses.
        if o.name.startswith('Jamb'):continue
        ev=o.evaluated_get(g)
        m=ev.to_mesh()
        m.calc_loop_triangles()
        if not m.loop_triangles:ev.to_mesh_clear();continue
        M=np.asarray(inv@ev.matrix_world,dtype='f')
        co=np.empty((len(m.vertices),3),'f')
        m.vertices.foreach_get('co',co.ravel())
        co=co@M[:3,:3].T+M[:3,3]
        idx=np.empty((len(m.loop_triangles),3),'i')
        m.loop_triangles.foreach_get('vertices',idx.ravel())
        abc=co[idx]
        normal=np.cross(abc[:,1]-abc[:,0],abc[:,2]-abc[:,0])
        mask=(normal**2).sum(axis=1)>4.e-20
        idx=idx[mask];normal=normal[mask]
        if not len(idx):ev.to_mesh_clear();continue
        slot=np.empty(len(mask),'i')
        m.loop_triangles.foreach_get('material_index',slot)
        slot=slot[mask]
        dye=[surface(k) for k in m.materials]
        code=np.array([k for k,_ in dye],'u1')[slot]
        rgb=np.asarray([d for _,d in dye],'f')[slot]
        # Project each triangle along its dominant normal for continuous metre UVs.
        axes=np.array([[1,2],[0,2],[0,1]])[abs(normal).argmax(1)]
        uv=np.take_along_axis(co[idx],axes[:,None,:],axis=2)
        if (code==9).any() and m.uv_layers.active:
            loops=np.empty((len(mask),3),'i')
            m.loop_triangles.foreach_get('loops',loops.ravel())
            portrait=np.empty((len(m.loops),2),'f')
            m.uv_layers.active.data.foreach_get('uv',portrait.ravel())
            portrait[:,1]=1-portrait[:,1]
            puv=portrait[loops[mask]]
            front=(code==9)&(abs((puv[:,1,0]-puv[:,0,0])*(puv[:,2,1]-puv[:,0,1])-(puv[:,2,0]-puv[:,0,0])*(puv[:,1,1]-puv[:,0,1]))>1e-11)
            head=np.asarray([p.co[:] for p in m.vertices])[idx].mean(1)
            front&=head[:,1]<-.093
            code[(code==9)&~front]=10
            uv[front]=puv[front]
            # Match the underlayer to the clumps so the scalp doesn't flash
            # through the simplified render strands at street distance.
            x,y,z=head.T
            crown=(z>.062+.009*np.cos(54*x)+.004*np.cos(133*x))&(y<-.034)
            code[crown]=12
            rgb[crown]=b.data.materials['Chestnut'].diffuse_color[:3]
        if name=='ValeKnight':
            # A projected gouge map joined to the same local frame as the dents.
            front=np.isin(code,[1,2,3,4])&(abs(normal[:,1])>.25*np.linalg.norm(normal,axis=1))
            raw=co[idx[front]]
            z=raw[:,:,2].copy()
            for a,d,q in [(.14,.315,.33),(.609,.397,.42),(1.087,.358,.25)]:
                z-=.106*q*np.clip((z-a)/(d+.106*q),0,1)
            uv[front,:,0]=raw[:,:,0]+.5
            uv[front,:,1]=1-(z+.046)*.5
            code[front]+=16
        # The local mirror maps Blender -Y to +X and screen-right to -Y.
        # It supplies the reversal that Workshop normally does per loop.
        verts.append(co);faces.append(idx+offset);offset+=len(co)
        codes.append(code);colours.append(rgb);coords.append(uv)
        ev.to_mesh_clear()
    v=np.concatenate(verts);f=np.concatenate(faces)
    # Apply the actor's scale only after reading the portrait and score
    # projections in sculpt space. World translation and yaw stay in Burgh.
    assert np.allclose(root.scale,root.scale.x) and root.scale.x>0
    v*=root.scale.x
    uv=np.concatenate(coords);ids=np.concatenate(codes);rgb=np.concatenate(colours)
    assert np.isfinite(v).all() and np.isfinite(uv).all()
    a=uv[:,1]-uv[:,0];d=uv[:,2]-uv[:,0]
    assert np.all(abs(a[:,0]*d[:,1]-d[:,0]*a[:,1])>0),name
    visibility=exposure(v,f)
    v=v[:,[1,0,2]]*np.array([-1,-1,1],'f')
    # The sleeve fringe can dip under the floor. The soles set the origin.
    data=np.zeros(len(f),dtype=[('slot','u1'),('rgb','u1',(3,)),('finish','u1'),
                  ('corners',[('vertex','<u4'),('uv','<f4',(2,))],(3,))])
    data['rgb']=np.clip(np.round(255*np.maximum(rgb,0)**(1/2.2)),0,255)
    data['finish']=ids;data['corners']['vertex']=f;data['corners']['uv']=uv
    assert data.itemsize==41
    with (WORK/(name+'.btk')).open('wb') as stream:
        stream.write(struct.pack('<4sIII32s',b'BTK3',len(v),len(f),1,b'Figures'))
        stream.write(v.astype('<f4').tobytes())
        stream.write(np.round(visibility*255).astype('u1').tobytes())
        stream.write(data.tobytes())
    print(name,'V',len(v),'T',len(f),'extents',v.min(0),v.max(0),'finishes',np.unique(ids),'seconds',round(time.perf_counter()-started,1),flush=True)

def loose_robe(col):
    """Recut the archived High Wynd sculpt before mesh and weight export."""
    fastenings=('Sash |','Narrow girdle','Sewn edging','Chain of office',
                'Cabochon setting','Hollow boss','Boss inlay','Fluted star')
    panels=('Undergown','Outer robe','Orphrey','Twisted selvage','Worn couching','Plaited trim')

    def smooth(t):
        t=np.clip(t,0.,1.)
        return t*t*(3.-2.*t)

    def drape(points,width):
        p=np.empty((len(points),width),'f')
        points.foreach_get('co',p.ravel())
        x,y,z=p[:,:3].T
        # Let the existing hem and train keep their ground contacts. Carry
        # the open front and both stitched facings up beneath the mantle.
        t=smooth((z-.42)/.73)
        a=np.arctan2(x,-y)
        # Release the gathers at the former girdle. Long ridges are shared
        # by the velvet, its braid and the darker layer behind the opening.
        folds=.011*np.sin(14*a+.9*np.sin(3*a)+1.6*z)+.005*np.cos(23*a-2*z)
        fullness=.048*smooth((z-.43)/.56)+.027*smooth((z-.91)/.24)
        tuck=smooth((z-1.035)/.115)
        x+=(fullness+folds*t)*np.sin(a)
        y-=(.82*fullness+folds*t-.026*tuck)*np.cos(a)
        z+=.378*t
        points.foreach_set('co',p.ravel())

    for ob in list(col.objects):
        if ob.name.startswith(fastenings):
            col.objects.unlink(ob)
        elif ob.name.startswith(panels):
            if ob.type=='MESH':
                drape(ob.data.vertices,3)
                ob.data.update()
            else:
                for spline in ob.data.splines:
                    drape(spline.points,4)
    b.context.view_layer.update()

def open_cast():
    b.ops.wm.open_mainfile(filepath=str(FOLDER/'HighWynd.blend'))
    figures={o['Model']:col for col in b.context.scene.collection.children
             for o in col.objects if not o.parent and 'Model' in o}
    assert set(figures)==set(NAMES),sorted(figures)
    loose_robe(figures['ValeSorcerer'])
    return figures

if __name__=='__main__':
    chosen=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else NAMES
    figures=open_cast()
    if 'ValeKnight' in chosen:
        atlas=next(im for im in b.data.images if im.name.startswith('Steel |'))
        (WORK/'PlateScores.png').write_bytes(atlas.packed_file.data)
    for name in chosen:bake(figures[name],name)

