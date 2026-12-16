"""Skinned guard for the open court, authored in the same axes as the
portrait. Transfer the evaluated sculpt, with a compact game silhouette and
separate BTK3 finishes for the dyed leather, jute, skin and eyes.
"""
from math import sin, cos
from pathlib import Path
import bpy
from mathutils import Matrix, Vector
from Keep import Carving
from CourtRegalia import prop

PALETTE={
    "Arm and shoulder complexion":"75_168_112_86", "Weathered skin":"75_143_91_72",
    "Hand woven tow":"76_139_96_61", "Sackcloth | cowl":"76_77_57_44",
    "Sackcloth | binding":"76_57_45_31","Cut bias":"76_93_66_43",
    "Greased black cord":"64_44_33_24","Sinew":"56_187_144_104",
    "Waxed thread":"56_136_108_73","Frayed edges":"56_108_77_49",
    "Sooted wool":"56_57_53_47","Blackened glove":"64_47_36_29",
    "Hammered iron":"34_117_110_96","Tarnish":"59_106_78_53","Eyelets":"59_136_94_48",
    "Heavy tanned apron":"64_86_55_38","Oiled oxhide":"64_58_41_31",
    "Scuffed boots":"64_57_41_32","Sclera":"77_235_209_177",
    "Hazel":"77_89_65_36","Limbal ring":"77_30_24_19","Pupil":"77_8_6_5",
    "Moisture":"77_246_248_244","Iris filaments":"77_148_106_54",
    "Heavy tanned apron | dried blood":"78_99_65_46","Oiled oxhide | dried blood":"78_86_51_37"
}


def eyelid(side,upper):
    """Curved, fleshy shells that close over the cornea and its catchlights."""
    from math import sin,cos,sqrt,radians
    from HeadsmanRig import eye_centre, LID_TRAVEL
    cx,cy,cz=eye_centre(side)
    direction=1 if upper else -1
    m=Carving()
    rows=[]
    margin=[]
    fold=[]
    # At closure the two rims share a shallow arc below the pupil. Generate
    # backwards from there so the same fit survives an independent eye turn.
    for i in range(41):
        u=i/20.-1.
        x=.01545*u
        radius=.01799-.00136*u*u
        r=sqrt(radius*radius-x*x)
        seam=-.129+.161*u*u+.048*u*side
        start=seam+radians(LID_TRAVEL[upper])-direction*.026
        def point(a,offset):
            theta=start+direction*a
            return (cx+x,cy-(r+offset)*cos(theta),cz+(r+offset)*sin(theta))
        # The back tapers into the sculpt under the brow and cheek.
        path=[(0.,-.00034),(.021,.00002),(.055,.00027),(.1,.00022),
              (.17,.00031),(.25,.00039),(.36,.0003),(.48,.00012),(.62,0.),
              (.75,-.00045),(.87,-.0015),(1.01,-.0032)]
        rows.append([point(*p) for p in path]+[point(t,-.00165-.0027*t*t) for t,_ in reversed(path)])
        margin.append(point(.022,.00014))
        fold.append(point(.335+.055*u*u,.00034))
    m.loft(rows,'75_147_84_69' if upper else '75_145_77_67')
    # A darker lash root and warm lower waterline keep the resting stare legible.
    m.tube(margin,.00039 if upper else .00029,'75_58_30_26' if upper else '75_129_59_52',6,axis=(0,0,1))
    m.tube(fold,.00018,'75_105_58_49',5,axis=(0,0,1))
    ob=m.finish(('Upper' if upper else 'Lower')+' lid '+('L' if side>0 else 'R'))
    tag=ob.data.attributes.new("anatomy","INT","POINT")
    tag.data.foreach_set("value",[6 if upper else 7]*len(ob.data.vertices))
    return ob


def close_glove(co):
    # The portrait has an open, relaxed hand. Bend the leather and sewn
    # details together, preserving the thickness across the fingertips.
    x,y,z=co
    flex=min(1.,max(0.,(.93-z)/.11))
    x-=.028*flex
    y-=.023*flex
    z+=.016*flex*flex
    if x>-.306 and z<.875:
        t=min(1.,(.875-z)/.020)
        arc=(x+.306)/.035*t*t*(3.-2.*t)
        d=.035-(z-.841)
        x+=d*sin(arc)-.035*arc
        z+=d*(1.-cos(arc))
        y-=.14*min(1.,arc)*(y+.184)
    elif x>-.268 and .875<=z<.943:
        t=min(1.,(z-.875)/.013,(.943-z)/.026)
        arc=(x+.268)/.037*t*t*(3.-2.*t)
        d=.037+(z-.899)
        x+=d*sin(arc)-.037*arc
        z-=d*(1.-cos(arc))
        y-=.009*(1.-cos(arc))
    return x,y,z


def costume():
    b=bpy
    path=Path(__file__).resolve().parents[1]/'docs/design/characters/ThreeStrangers-v8.blend'
    with b.data.libraries.load(str(path)) as (_,data):
        data.collections=['III   /   Executioner']
    col=data.collections[0]
    scene=b.context.scene
    scene.collection.children.link(col)
    root=next(o for o in col.all_objects if not o.parent)
    source=[]
    for o in col.all_objects:
        if o.hide_render or o.type not in ('MESH','CURVE') or not o.active_material:continue
        dye=o.active_material.name.partition(' | ')[2].partition('.')[0]
        if dye not in PALETTE:continue
        if o.type=='CURVE':
            o.data.bevel_resolution=0
            o.data.resolution_u=2
        for mod in o.modifiers:
            if mod.type=='SUBSURF':mod.levels=min(1,mod.levels)
        source.append((o,PALETTE[dye]))
    b.context.view_layer.update()
    dg=b.context.evaluated_depsgraph_get()
    local=Matrix.Diagonal((*root.scale,1.))@root.matrix_world.inverted()
    # The fine nap, stubble and skin breakup are shaded at pixel scale.
    # Preserve the hood apertures, the stitching and the separate pupils.
    for ob,dye in source:
        if ob.type!='MESH':continue
        n=len(ob.evaluated_get(dg).data.polygons)
        limit=14600 if dye.startswith('75') else 10300 if 'Hood |' in ob.name else 4500
        if n>limit:
            d=ob.modifiers.new('Camera distance','DECIMATE')
            d.ratio=max(.016,limit/n)
    b.context.view_layer.update()
    parts=[]
    for ob,dye in source:
        ev=ob.evaluated_get(dg)
        mesh=b.data.meshes.new_from_object(ev,depsgraph=dg)
        if not len(mesh.polygons):continue
        mesh.transform(local@ev.matrix_world)
        # The portrait combines several UV sets. Use a single metric set for
        # the game material so newly joined accessories never read empty UVs.
        while mesh.uv_layers:mesh.uv_layers.remove(mesh.uv_layers[0])
        mesh.materials.clear()
        mesh.materials.append(b.data.materials.get(dye) or b.data.materials.new(dye))
        if 'Gloves |' in ob.name:
            for v in mesh.vertices:
                if v.co.x<0:
                    v.co=close_glove(v.co)
        # Preserve part membership across joins for the weight pass.
        tag=ob.name.split(' | ')[1].split('.')[0]
        role=next((i for i,prefix in enumerate((
            ('Eye L','Eye R'),('Visage','Hood','Eye turnbacks','Brow','Felled seams',
            'Folded sack','Mouth lacing','Puckered placket','Repairs','Crown stitches'),
            ('Anatomy','Bracer','Gloves','Strap pin'),('Boot','Quarter seam','Soles','Vamp','Breeches'),
            ('Apron','Leather patch','Patch','Rolled bib','Snagged warp')),1) if tag.startswith(prefix)),0)
        if role==5:
            # Cut enough room for the forward boot's cuff to pass inside
            # the skirt. Taper into the existing waist, including the trim.
            for v in mesh.vertices:
                t=min(1.,max(0.,(.965-v.co.z)/.42))
                ease=.26 if v.co.x>0 else .14
                v.co.x*=1.+ease*t*t*(3.-2.*t)
        layer=mesh.attributes.new("anatomy","INT","POINT")
        layer.data.foreach_set("value",[role]*len(mesh.vertices))
        obj=b.data.objects.new('Court | '+ob.name,mesh)
        scene.collection.objects.link(obj)
        parts.append(obj)
    parts.extend(eyelid(s,upper) for s in (-1,1) for upper in (False,True))
    scene.collection.children.unlink(col)
    b.context.view_layer.update()
    for o in parts:o.select_set(True)
    b.context.view_layer.objects.active=parts[0]
    b.ops.object.join()
    ob=parts[0]
    ob.name='ValeHeadsman'
    print('HEADSMAN',len(ob.data.vertices),len(ob.data.polygons),ob.dimensions[:],flush=True)
    return ob


def build():
    return {'ValeHeadsman':[costume(),prop()]}
