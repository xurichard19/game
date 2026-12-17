"""High Wynd physician. Retain the portrait's hat, mask, case and walking stick."""
from pathlib import Path
from math import sin, tau
import struct
import bpy
from mathutils import Matrix, Quaternion, Vector
import PhysicianSeat as seat


def build():
    path = Path(__file__).resolve().parents[1]/'docs/design/characters/ThreeStrangers-v8.blend'
    with bpy.data.libraries.load(str(path)) as (_, data):
        data.collections = ['I   /   Plague Doctor']
    col = data.collections[0]
    scene = bpy.context.scene
    scene.collection.children.link(col)
    root = next(o for o in col.all_objects if not o.parent)
    mask = col.all_objects['MD | Physician mask']
    mask.rotation_euler.z = 0
    head = set(mask.children_recursive)
    staff = set(col.all_objects['MD | Ebony walking stick'].children_recursive)
    sources = []
    for o in col.all_objects:
        if o.hide_render or o.type not in ('MESH','CURVE') or not o.active_material:
            continue
        dye = o.active_material.name.split(' | ')[-1]
        if o.name.startswith(('MD | Breeches','MD | Underskirt','MD | Frayed hem')):
            continue
        if dye == 'Wool nap' or (o.type == 'CURVE' and o not in head and o.data.bevel_depth < .001):
            continue
        if o.type == 'CURVE':
            o.data.bevel_resolution = 0
            o.data.resolution_u = 2
        for mod in o.modifiers:
            if mod.type == 'SUBSURF':
                mod.levels = min(1, mod.levels)
        sources.append((o,dye))
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    local = Matrix.Diagonal((*root.scale,1.)) @ root.matrix_world.inverted()
    boot = seat.boots(col,local)
    for o,dye in sources:
        if o.type == 'MESH':
            count = len(o.evaluated_get(dg).data.polygons)
            limit = 6500 if dye == 'Ivory hide' or o.name.endswith('Greatcoat') else 800
            if count > limit:
                o.modifiers.new('Street detail','DECIMATE').ratio = limit/count
    bpy.context.view_layer.update()
    parts = []
    for o,dye in sources:
        ev = o.evaluated_get(dg)
        mesh = bpy.data.meshes.new_from_object(ev,depsgraph=dg)
        if not mesh.polygons:
            continue
        mesh.transform(local @ ev.matrix_world)
        if o.name.startswith(('MD | Horn button','MD | Buttonhole','MD | Button stitch')) and mesh.vertices[0].co.z < 1.055:
            continue
        seat.position(mesh,o,boot,staff)
        while mesh.uv_layers:
            mesh.uv_layers.remove(mesh.uv_layers[0])
        code = 64
        if dye in ('Black serge','Black boiled wool','Soot black broadcloth','Fulled black silk','Black braid'):
            code = 56
        elif dye in ('Antique silver','Tarnished pewter','Pewter wire','Silver sulphide'):
            code = 34
        elif dye == 'Worn bell brass':
            code = 59
        elif 'glass' in dye or dye == 'Bottle green':
            code = 77
        rgb = [round(255*min(1,max(.002,c))**(1/2.2)) for c in o.active_material.diffuse_color[:3]]
        label = '%d_%d_%d_%d' % (code,*rgb)
        mesh.materials.clear()
        mesh.materials.append(bpy.data.materials.get(label) or bpy.data.materials.new(label))
        role = 2 if o in head else 0 if o in staff else 1
        mesh.attributes.new('joint','INT','POINT').data.foreach_set('value',[role]*len(mesh.vertices))
        part = bpy.data.objects.new(o.name,mesh)
        scene.collection.objects.link(part)
        parts.append(part)
    parts.append(seat.chair_and_legs())
    scene.collection.children.unlink(col)
    bpy.context.view_layer.update()
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    body = parts[0]
    body.name = 'ValePhysician'
    seat.stature(body.data)
    body.data.update()
    bpy.context.view_layer.update()
    assert abs(body.dimensions.z-(1.95-seat.DROP+seat.SHIN_GAIN+seat.TORSO_GAIN)) < .002
    print('PHYSICIAN',len(body.data.vertices),body.dimensions[:],flush=True)
    return {body.name:[body]}


def bind(body,out):
    # Blend the coat into the chest above the bent elbow. The palm stays
    # locked to the cane. All mask fittings rotate around the same joint.
    mesh = body.data
    assert {role.value for role in mesh.attributes['joint'].data} == {0,1,2}
    skin = bytearray()
    for v,role in zip(mesh.vertices,mesh.attributes['joint'].data):
        t = min(1,max(0,(v.co.z+seat.DROP-seat.SHIN_GAIN-1.18)/(.29+seat.TORSO_GAIN)))
        w = round(255*t*t*(3-2*t)) if role.value == 1 else 255
        skin.extend((role.value,0,0,0,w,255-w,0,0))
    bones = [('Root',-1,Vector()),('Chest',0,Vector((0,0,1.13-seat.DROP+seat.SHIN_GAIN))),
             ('Head',1,Vector((.009,-.047,.52+seat.TORSO_GAIN)))]
    frames = 270
    with (out/'ValePhysician.btr').open('wb') as f:
        f.write(struct.pack('<4s5if',b'BTR1',len(mesh.vertices),len(bones),frames,0,0,0.))
        for name,parent,pos in bones:
            f.write(struct.pack('<32si3f',name.encode(),parent,*pos))
        f.write(skin)
        for i in range(frames):
            a = tau*i/frames
            breath = sin(2*a+.19*sin(a))
            sway = .024*sin(a)+.005*sin(3*a)
            poses = [(bones[0][2],Quaternion()),
                     (bones[1][2]+Vector((0,-.003*breath,.007*breath)),
                      Quaternion((0,1,0),sway) @ Quaternion((1,0,0),.009*breath)),
                     (bones[2][2],Quaternion((0,1,0),-.55*sway) @ Quaternion((1,0,0),.014*sin(2*a-.8)))]
            for pos,q in poses:
                f.write(struct.pack('<7f',*pos,q.x,q.y,q.z,q.w))
