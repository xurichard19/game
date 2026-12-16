"""Skinned guard for the open court, authored in the same axes as the
portrait. Transfer the evaluated sculpt, with a compact game silhouette and
separate BTK3 finishes for the dyed leather, jute, skin and eyes.
"""
from pathlib import Path
import bpy
from mathutils import Matrix, Vector
from Keep import Carving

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
                x,y,z=v.co
                if x<0:
                    flex=min(1.,max(0.,(.93-z)/.11))
                    v.co.x-=.028*flex
                    v.co.y-=.023*flex
                    v.co.z+=.016*flex*flex
        # Preserve part membership across joins for the weight pass.
        tag=ob.name.split(' | ')[1].split('.')[0]
        role=next((i for i,prefix in enumerate((
            ('Eye L','Eye R'),('Visage','Hood','Eye turnbacks','Brow','Felled seams',
            'Folded sack','Mouth lacing','Puckered placket','Repairs','Crown stitches'),
            ('Anatomy','Bracer','Gloves'),('Boot','Quarter seam','Soles','Vamp','Breeches'),
            ('Apron','Leather patch','Patch','Rolled bib')),1) if tag.startswith(prefix)),0)
        layer=mesh.attributes.new("anatomy","INT","POINT")
        layer.data.foreach_set("value",[role]*len(mesh.vertices))
        obj=b.data.objects.new('Court | '+ob.name,mesh)
        scene.collection.objects.link(obj)
        parts.append(obj)
    scene.collection.children.unlink(col)
    b.context.view_layer.update()
    for o in parts:o.select_set(True)
    b.context.view_layer.objects.active=parts[0]
    b.ops.object.join()
    ob=parts[0]
    ob.name='ValeHeadsman'
    print('HEADSMAN',len(ob.data.vertices),len(ob.data.polygons),ob.dimensions[:],flush=True)
    return ob


def prop():
    # A single decorative silhouette in the gloved hand. Dull, oxide-dark
    # faces, a battered silver crescent and the regent's broken lozenge.
    m=Carving()
    iron='34_104_114_122'
    rim='34_199_205_196'
    leather='64_51_35_26'
    wood='33_91_66_45'
    m.turn(0,0,-.19,[(0,.02),(.022,.026),(.091,.022),(.19,.019),(.48,.022),(.89,.027),(.93,.032),(1.04,.025)],wood,14)
    for z in (-.16,-.135,.086,.103,.726,.742,.861,.902):
        m.turn(0,0,z,[(0,.026),(.004,.029),(.012,.027)],iron,16)
    for i in range(12):
        m.turn(0,0,-.127+i*.017,[(0,.021),(.003,.024),(.015,.024),(.019,.021)],leather,12)
    # Curved silhouette swept in the XZ plane, with a narrow highlight band.
    for inner,outer,dye in [(0.,.762,iron),(.762,.786,'34_110_102_93'),(.786,1.,rim)]:
        rings=[]
        for j in range(29):
            s=j/14-1
            def point(t,d):
                return (.012+t*(.314-.042*s*s),d*(.025-.020*t),.806+s*(.056+.181*t*t)+.031*t)
            rings.append([point(t,d) for t,d in ((inner,-1),(outer,-1),(outer,1),(inner,1))])
        m.loft(rings,dye)
    m.tablet(-.01,0,.739,.135,.073,.14,iron,.01)
    for s in (-1,1):
        def trim(path,r,dye):
            m.tube([(x,s*(.028-.071*x),z) for x,z in path],r,dye,6,axis=(0,1,0))
        trim([(.06,.816),(.114,.77),(.17,.822),(.114,.859),(.06,.816)],.0027,'59_151_104_61')
        for x in (-.047,-.012,.018):
            m.tube([(x,.034*s,.811),(x,.043*s,.811)],.008,rim,8,axis=(1,0,0))
    # +Z in the drawing points down and out from the body.
    A=Vector((-.614,-.146,-.776)).normalized()
    B=Vector((-.79,-.017,.61))
    C=A.cross(B).normalized()
    B=C.cross(A)
    center=Vector((-.284,-.184,.878))
    m.p=[tuple(center+B*x+C*y+A*z) for x,y,z in m.p]
    return m.finish('ValeHeadsmanRegalia')


def build():
    return {'ValeHeadsman':[costume(),prop()]}
