"""Bring Poly Haven household objects into the BTK3 kit with metre-scale origins."""
import bpy
import bmesh
from mathutils import Matrix, Vector
from WyndSources import ROOT, GOODS


def build():
    result = {}
    for key, asset in GOODS.items():
        bpy.ops.import_scene.gltf(filepath=str(ROOT / (asset + "_1k.gltf")))
        group = [o for o in bpy.context.selected_objects if o.type == 'MESH']
        corners = [o.matrix_world @ Vector(v) for o in group for v in o.bound_box]
        lo = Vector(map(min, zip(*corners)))
        hi = Vector(map(max, zip(*corners)))
        origin = Vector(((lo.x + hi.x)/2, (lo.y + hi.y)/2, lo.z))
        print(key, "size in metres", hi-lo)
        for o in group:
            mesh = o.data
            mesh.transform(Matrix.Translation(-origin) @ o.matrix_world)
            o.parent = None
            o.matrix_world = Matrix.Identity(4)
            # glTF splits points at UV seams. Blender can keep the authored
            # charts on face corners while sharing the geometry for the bake.
            bm = bmesh.new()
            bm.from_mesh(mesh)
            bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.000001)
            bm.to_mesh(mesh)
            bm.free()
            mesh.uv_layers.active.name = 'Leaf'
            for corner in mesh.uv_layers.active.uv:
                corner.vector.y = 1.-corner.vector.y
            for mat in mesh.materials:
                mat.name = "60_255_255_255"
        result[key] = group
    return result
