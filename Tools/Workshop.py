"""Rebuild editable Blender sources and hand their evaluated mesh data to UE.

The working Blender scene is a staging artifact and all model dimensions are metres.
No startup scripts or downloaded code are required. See docs/architecture.md.
"""
import sys
import struct
import re
from math import cos, sin, pi, tau
from pathlib import Path
import bpy
from mathutils import Vector as V

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import Keep
import Vesper
import MoonInn
import SupperLinen
import SupperOrchard
import WyndArch
import Finery
import WyndGarden
import WyndMasonry

OUT=HERE.parent / "Saved" / "Dev" / "Workshop"
SOURCES=OUT.parent / "ForestSources"
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.edit.use_global_undo=False

def raven():
    """Hooded stone raven on an octagonal fluted corbel. Model faces local +X."""
    m=Keep.Carving()
    dark,light,brass='17_92_93_96','17_126_122_117','1_193_148_82'
    m.turn(0,0,-.015,[(0,.226),(.035,.24),(.056,.24),(.085,.208),(.095,.213),(.112,.21),
                        (.14,.178),(.216,.16),(.23,.186),(.25,.193),(.277,.174)],light,16,.075)
    def body(rings,mat):
        m.loft([[(x+r*cos(a),s*sin(a),z) for a in Keep.circle(20)] for x,z,r,s in rings],mat)
    body([(-.075,.248,.02,.031),(-.046,.26,.104,.087),(-.015,.304,.125,.103),(.012,.393,.14,.121),
          (.042,.506,.123,.108),(.049,.578,.105,.088),(.078,.646,.101,.094),(.104,.691,.09,.081),
          (.099,.727,.069,.061),(.103,.752,.033,.031),(.103,.755,.015,.011)],dark)
    m.tube([(.144,0,.688),(.205,0,.684),(.271,0,.673),(.303,0,.652),(.306,0,.636)],
           [.047,.041,.026,.011,.002],dark,12,False,(0,1,0))
    for side in (-1,1):
        m.tube([(.134,side*.072,.696),(.134,side*.088,.696),(.134,side*.091,.696)],
               [.017,.013,.003],brass,10,False,(0,0,1))
        for i in range(8):
            y=side*(.111-i*.0045)
            m.tube([(.044-i*.012,y,.522-i*.012),(-.051,y*1.19,.443-i*.017),
                    (-.128-i*.004,y,.344-i*.015),(-.218-i*.006,y*.48,.262-i*.015)],
                   [.017,.028,.018,.003],dark if i%2 else '17_104_105_106',8,False,(0,1,0))
        for i in range(3):
            y=side*(.067+.028*(i-1))
            m.tube([(.023,y,.332),(.069,y,.267),(.155,y,.255),(.166,y,.238)],
                   [.018,.012,.01,.004],light,8,False,(0,1,0))
    return m.finish("Watchman")

def natural(scene,prefix,slot,width):
    """Centre the scanned models individually, preserving the original UV channels."""
    path=SOURCES/scene/(scene+"_2k.gltf")
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path), import_pack_images=False)
    source=sorted([o for o in set(bpy.data.objects)-before if o.type=="MESH"],key=lambda o:o.name)
    assert len(source)==(4 if prefix=="Fern" else 6), (path,len(source))
    result={}
    for i,o in enumerate(source):
        name=prefix+chr(ord("A")+i)
        mesh=o.data
        mesh.transform(o.matrix_world)
        lo=[min(v.co[k] for v in mesh.vertices) for k in range(3)]
        hi=[max(v.co[k] for v in mesh.vertices) for k in range(3)]
        extent=max(hi[j]-lo[j] for j in (0,1))
        center=V(((lo[0]+hi[0])*.5,(lo[1]+hi[1])*.5,lo[2]))
        for vert in mesh.vertices:
            vert.co=(vert.co-center)*(width/extent)
        o.parent=None
        o.matrix_world.identity()
        o.location=(0.,0.,0.)
        o.rotation_mode="XYZ"
        o.rotation_euler=(0.,0.,0.)
        o.scale=(1.,1.,1.)
        o.name=name
        for mat in mesh.materials:
            mat["blackthorn_slot"]=slot
        result[name]=[o]
    return result

def visibility(mesh,inn=False):
    """Bake near-field occlusion into a byte per vertex, once at export."""
    from mathutils.bvhtree import BVHTree
    from math import sqrt
    count=20 if inn else 48
    reach=.19 if inn else .085
    samples=[]
    for i in range(count):
        a=i*2.39996323
        r=sqrt((i+.5)/count)
        samples.append(V((r*cos(a),r*sin(a),sqrt(1.-r*r))))
    tree=BVHTree.FromPolygons([v.co for v in mesh.vertices],
                              [t.vertices[:] for t in mesh.loop_triangles],all_triangles=True)
    # The lamp hangs to the left of the cloth. Record a soft penumbra on
    # the horizontal receivers where shadow maps miss the small fruit.
    area=[V((-.43+.28*cos(a),.57+.28*sin(a),1.98)) for a in Keep.circle(16)]
    for v in mesh.vertices:
        start=v.co+v.normal*.00025
        basis=v.normal.to_track_quat('Z','Y').to_matrix()
        cover=0.
        for ray in samples:
            hit=tree.ray_cast(start,basis @ ray,reach)[3]
            if hit is not None:
                cover+=(1.-hit/reach)**2
        ambient=1.-cover/count
        if not inn and v.normal.z>.67 and .76<v.co.z<.82:
            blocked=0.
            for target in area:
                d=tree.ray_cast(start,(target-start).normalized(),.16)[3]
                if d is not None: blocked+=1.-(d/.16)**2
            ambient*=1.-.39*blocked/len(area)
        yield round(255*ambient)


def charts(mesh):
    """Orient planks with each joined timber's long axis. Coordinates in metres."""
    import bmesh
    bm=bmesh.new()
    bm.from_mesh(mesh)
    uv=bm.loops.layers.uv.get("Leaf") or bm.loops.layers.uv.new("Surface")
    kinds=[int(m.name.split('_')[0]) for m in mesh.materials]
    # Group the boards before projection so grain never rotates midway down a post.
    for face in bm.faces:
        if face.tag or kinds[face.material_index]!=33: continue
        face.tag=True
        part=[face]
        for f in part:
            for edge in f.edges:
                for g in edge.link_faces:
                    if not g.tag and g.material_index==face.material_index:
                        part.append(g)
                        g.tag=True
        points=[v.co for f in part for v in f.verts]
        span=[max(p[i] for p in points)-min(p[i] for p in points) for i in range(3)]
        grain=span.index(max(span))
        for f in part:
            f.smooth=True
            project(f,uv,grain)
    for f in bm.faces:
        if not f.tag:
            f.smooth=True
            if kinds[f.material_index]==50:
                # Drop from the peg line drives the wind weight on both
                # sides of the folds. Project across the turned hems too.
                for loop in f.loops:
                    p=loop.vert.co
                    loop[uv].uv=(p.y+.16*p.x,-p.z)
            elif kinds[f.material_index] not in (49,60):
                project(f,uv)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def project(face,uv,grain=None):
    n=face.normal
    i,j=(0,1) if abs(n.z)>.707 else ((1,2) if abs(n.x)>abs(n.y) else (0,2))
    if j==grain: i,j=j,i
    for loop in face.loops:
        p=loop.vert.co
        loop[uv].uv=(p[i],p[j])


def export(name,objects,finish="Inn"):
    # Stream geometry directly to Unreal's editor module. Keep face material IDs
    # and tint intact without relying on the FBX importer to guess axis or units.
    positions,indices,light=bytearray(),bytearray(),bytearray()
    slots=[]
    inn=name in ("MoonInn","Crescent","WyndIvy") or name.startswith(("Inn","Vale"))
    if inn:
        for original in objects: charts(original.data)
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    for original in objects:
        obj=original.evaluated_get(graph)
        mesh=obj.to_mesh()
        mesh.transform(obj.matrix_world)
        mesh.calc_loop_triangles()
        if name=="Supper" or inn:
            light.extend(visibility(mesh,inn))
        offset=len(positions)//12
        for vertex in mesh.vertices:
            positions.extend(struct.pack("<3f",*vertex.co))
        uv=mesh.uv_layers.active
        for face in mesh.loop_triangles:
            if face.area < 1.e-11: continue
            mat=mesh.materials[face.material_index] if mesh.materials else None
            label=mat.get("blackthorn_slot",mat.name.split(".")[0]) if mat else '13_128_126_119'
            label={"fern_02":"Fern","rock_moss_set_01":"MossRock"}.get(label,label)
            match=re.fullmatch(r"(\d+)_(\d+)_(\d+)_(\d+)",label)
            slot=label
            r,g,b=255,255,255
            if match:
                code,r,g,b=map(int,match.groups())
                slot="Moor"
                if name=="WyndLantern" and code==37:
                    slot="Glass"
                if inn:
                    slot="Line" if code==50 else name if code==60 else finish
                elif light:
                    slot="Supper"
                    r,g,b=code,r,255
            if slot not in slots: slots.append(slot)
            indices.extend(struct.pack("<4B",slots.index(slot),r,g,b))
            if inn: indices.append(code)
            for corner in reversed(face.loops):
                k=mesh.loops[corner].vertex_index
                if slot=="Moor": u,v=code,0.
                elif slot=="Glass": u,v=code,(mesh.vertices[k].co.z-.065)/.294
                else:
                    u,v=uv.data[corner].uv
                    if not light: v=1.-v
                indices.extend(struct.pack("<Iff",offset+k,u,v))
        obj.to_mesh_clear()
    assert len(positions) and len(indices)
    faces=len(indices)//(41 if inn else 40)
    magic=0x334b5442 if inn else (0x324b5442 if light else 0x314b5442)
    with (OUT/(name+".btk")).open("wb") as stream:
        stream.write(struct.pack("<4I",magic,len(positions)//12,faces,len(slots)))
        for label in slots: stream.write(struct.pack("<32s",label.encode("ascii")))
        stream.write(positions)
        stream.write(light)
        stream.write(indices)
    if name in ("ValeHandReach","ValeHandRight","ValeHandKnife"):
        # The glove has disconnected plates and seams. Keep all of a digit's
        # islands on the same clock irrespective of their distance to the palm.
        starts=list(objects[0]["digit_starts"])
        assert len(starts)==6 and starts[-1]==len(positions)//12
        assert all(a<b for a,b in zip(starts,starts[1:]))
        (OUT/(name+".digits")).write_bytes(struct.pack("<6I",*starts))
    print("MODEL",name,faces,slots,flush=True)

if "--vale" in sys.argv:
    from importlib import import_module
    church=["ValeSanctuary","ValeRites","ValeSepulchre","ValeProcession"]
    keep=["ValePhysician","ValeFeast","ValeTurnpike","ValeAudience","ValeSeat","ValeGaol","ValeYardCourt","ValeHeadsman","ValeOssuary","ValeCliffWork",
          "ValeHouseholdKeep","ValeChambers","ValeTurrets","ValeUndercroft","ValeVise",
          "ValeGrandHall","ValeGrandGallery","ValeRoyalScreen","ValeBellHollows","ValeHollowRail"]
    wynd=["ValeRooms","ValeHearth","ValeHousehold","ValeTrades","ValeGarret","ValeRemnants","ValeGoods"]
    armory=["ValeArmory","ValeDisplay","ValeLockers","ValeConsole"]
    stores=["ValeKnife","ValeSidearm","ValeCompact","ValeLongCase","ValeHands"]
    selection=sys.argv[sys.argv.index("--vale")+1:]
    for module in selection or ["ValeKeep","ValeCathedral","ValeHouses","ValeStreet","ValeBridges","ValeCrags","ValeYard","ValeIron","ValeTrade","ValeBanks",
                                "ValeLanding","ValeWynd","ValeUnderwood","ValeWayside","ValeChurchyard","ValeQuayside","ValeCrofts",
                                "ValeSpeleothem",*church,*keep,*wynd,*armory,*stores]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        finish=next((name for name,group in (("Armory",armory),("Stores",stores),("Bothy",wynd),
                                             ("Orra",church),("Keep",keep)) if module in group),"Inn")
        for name,objects in import_module(module).build().items():
            assert name.startswith("Vale")
            moving_hands=("ValeHandLeft","ValeHandSupport","ValeHandRifle","ValeHandRight","ValeHandKnife")
            if name in ("ValeBent","ValeBracken","ValeSward","ValeHeather","ValeWhin","ValeFoxglove"):
                export(name,objects,"Sward")
            else:
                export(name,objects,"Gauntlet" if name in moving_hands else finish)
        if module=='ValePhysician':
            import ValePhysician
            ValePhysician.bind(objects[0],OUT)
        if module=="ValeHeadsman":
            # Bind after projection so the point order is identical to BTK3.
            import HeadsmanRig
            HeadsmanRig.bind(objects,OUT)
            import CourtPatina, CourtRegalia
            CourtPatina.bake(OUT)
            CourtRegalia.preview(objects[1],OUT/'CourtPatina.png')
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(module+".blend")),compress=True)
    sys.exit(0)

if "--conifers-only" in sys.argv:
    import Conifers
    for name,objects in Conifers.build().items():
        export(name,objects)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"Conifers.blend"),compress=True)
    sys.exit(0)

if "--lantern-only" in sys.argv:
    export("WyndLantern",WyndMasonry.build()["WyndLantern"])
    sys.exit(0)

if "--ivy-only" in sys.argv:
    export("WyndIvy",[WyndGarden.wall_ivy()])
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"WyndIvy.blend"),compress=True)
    sys.exit(0)

if "--inn-only" in sys.argv:
    inn=MoonInn.inn()
    for name,objects in inn.items():
        export(name,objects)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"MoonInn.blend"),compress=True)
    sys.exit(0)

SupperLinen.twill(OUT/"WyndTwill.png")
SupperOrchard.skin(OUT/"OrchardSkin.png")
if "--supper-only" in sys.argv:
    obj=MoonInn.supper(Keep.Carving())
    export("Supper",[obj])
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"Supper.blend"),compress=True)
    sys.exit(0)

kit=Keep.build()
kit.update(Vesper.build())
for module in (MoonInn,WyndArch,Finery,WyndGarden,WyndMasonry):
    kit.update(module.build())
kit["Watchman"]=[raven()]
kit.update(natural("fern_02","Fern","Fern",.90))
kit.update(natural("rock_moss_set_01","MossRock","MossRock",2.))
if "--stone-only" not in sys.argv:
    import Conifers
    kit.update(Conifers.build())

for i,(key,items) in enumerate(kit.items()):
    export(key,items)
    # Separate the assets on a gallery floor for inspection in Blender.
    for ob in items:
        if ob.parent is None: ob.location += V(((i%5)*13,(i//5)*14,0))
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"Blackthorn.blend"),compress=True)
