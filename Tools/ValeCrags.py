"""Greywater's basalt outcrops, facing +X. The surveyed centre sits in the rock.

Blender welds the joint blocks, cuts fractures at full resolution, then reduces
the eroded shell once. The game only instantiates the resulting surface.
"""
from math import cos, sin, tau
from random import Random

import bmesh
import bpy
from mathutils.bvhtree import BVHTree
from mathutils.noise import noise, noise_vector, seed_set

from Keep import Carving


def bedrock(rng, courses):
    """Cooling joints run through several beds. Some beds project as shelves."""
    m = Carving()
    rand = rng.uniform

    def mass(x, y, bottom, top, depth, radius, spin, sides):
        # Uneven polygonal section. The two weathered ends break at different
        # angles, leaving small undercuts even where two strata meet.
        outline = []
        for i in range(sides):
            a = tau * (i+rand(-.18,.18))/sides + spin
            outline.append((cos(a)*depth*rand(.82,1.16), sin(a)*radius*rand(.8,1.18)))
        h = top-bottom
        beds = []
        for t, taper in ((0.,rand(.47,.77)), (rand(.09,.22),1.),
                         (rand(.73,.91),rand(.86,1.05)), (1.,rand(.52,.85))):
            slope = rand(-.04,.04)
            beds.append([(x+dx*taper+rand(-.07,.07)*depth,
                          y+dy*taper+rand(-.08,.08)*radius,
                          bottom+h*(t+rand(-.075,.075))+slope*dy)
                         for dx,dy in outline])
        m.loft(beds, "32_84_84_82")

    # Overlapping buttresses at the rear anchor the whole escarpment.
    for y in (-4.,0.,4.):
        mass(-.94,y,rand(-9.6,-8.4),rand(5.3,8.4),2.68,3.34,rand(-.5,.5),9)
    for i in range(8):
        y = (i-3.5)*1.65+rand(-.41,.41)
        spin = rand(.06,1.)
        radius = rand(.83,1.53)
        x = rand(.56,1.86)
        base, crest = rand(-10.,-8.5), rand(5.4,11.2)
        if i in (0, 7):
            crest -= rand(1.,3.6)
        h = (crest-base)/rng.randint(courses[0],courses[1])
        while base < crest-.1:
            end = min(crest,base+h*rand(.58,1.61))
            if crest-end < .6:
                end = crest
            overhang = rand(-.42,.56)
            mass(x+overhang,y,base-.23,end+.15,rand(1.28,2.18),
                 radius,spin,rng.randint(5,8))
            # Spalls left on the exposed noses of the beds.
            if rng.random() < .58 and end < crest-.45:
                mass(x+overhang+1.35,y+rand(-.69,.69),end-rand(.4,1.75),
                     end+.06,rand(.53,.98),rand(.42,1.54),spin,6)
            base = end
    # Loose angular talus fans out at the foot of the rock.
    for i in range(28):
        y = rand(-6.,6.)
        h = rand(.5,2.8)
        base = rand(-10.,-8.)
        mass(rand(1.65,3.54),y,base,base+h,rand(.65,1.44),
             rand(.43,1.17),rand(0.,tau),6)
    return m


def shell(obj):
    # Unite the individual pieces so neither seams nor orphaned fragments
    # can show when looking up from directly under a ledge.
    bpy.context.view_layer.objects.active = obj
    obj.data.remesh_voxel_size = .092
    bpy.ops.object.voxel_remesh()
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    front = [min(bm.verts, key=lambda v: v.co.x)]
    front[0].tag = True
    for v in front:
        for edge in v.link_edges:
            other = edge.other_vert(v)
            if not other.tag:
                front.append(other)
                other.tag = True
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.tag], context='VERTS')
    bmesh.ops.smooth_vert(bm, verts=list(bm.verts), factor=.41,
                          use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(obj.data)
    bm.free()


def weather(mesh, dip, lean, phase):
    """Displace the solid in three dimensions before carving the narrow seams."""
    for v in mesh.vertices:
        x,y,z = v.co
        u,vv,w = noise_vector((x*.38, y*.51 + phase, z*.32))
        # Oblique compression and differential erosion along the bedding.
        joint = y+z*.15 + .31*u + x*.17
        layer = z+x*.11 + y*.37 + .23*vv
        seam = min(abs(joint-j) for j in (-5.3,-3.2,-.84,.61,2.98,4.57))
        slit = min(abs(layer-j) for j in (-7.3,-4.51,-3.12,.52,1.44,4.9,7.62))
        cut = max(0.,1.-seam/.33)**2 + max(0.,1.-slit/.29)**2
        # Differential erosion exposes thin angular shelves on each bed.
        # Break up their edges in the solid so the roofs of caves catch light.
        flake = noise((x*.92, joint*1.38+phase, layer*2.64))
        grain = noise((x*3.51,y*3.47,z*3.13+phase))
        shelf = abs(noise((x*.54,joint*.63,layer*1.31+phase)))
        lip = .26*min(1., 2.7*shelf) + .32*flake + .10*grain
        v.co = (x+.88*u+lip-.68*cut-.062*z,
                y+.49*vv+lean*z+.067*grain,
                z+.5*w+dip*y-.123*x+.12*flake+.046*grain)


def dress(obj, count):
    # Resample after displacement to fuse crossing lips of the deepest joints.
    shell(obj)
    # Quadric error keeps the crests and thins out the quieter planes.
    mod = obj.modifiers.new('Preserve ledges', 'DECIMATE')
    mod.ratio = count / (2*len(obj.data.polygons))
    mod.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=mod.name)
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.smooth_vert(bm, verts=list(bm.verts), factor=.24,
                          use_axis_x=True, use_axis_y=True, use_axis_z=True)
    # An edge collapse in a narrow crevice can push adjacent lips together.
    # Relax just those vertices rather than blurring the whole cliff again.
    bm.faces.ensure_lookup_table()
    for _ in range(6):
        tree = BVHTree.FromBMesh(bm)
        hits = {v for i,j in tree.overlap(tree) if i<j
                for v in (*bm.faces[i].verts,*bm.faces[j].verts)}
        if not hits:
            break
        bmesh.ops.smooth_vert(bm, verts=list(hits), factor=.5,
                              use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(mesh)
    bm.free()
    lo = [min(v.co[i] for v in mesh.vertices) for i in range(3)]
    hi = [max(v.co[i] for v in mesh.vertices) for i in range(3)]
    scale = [size/(b-a) for a,b,size in zip(lo,hi,(8.,14.,20.))]
    for v in mesh.vertices:
        v.co = tuple((p-(a+b)*.5)*s for p,a,b,s in zip(v.co,lo,hi,scale))
    mesh.update()
    # Finish 48 projects wet rock across adjacent pieces in world space.
    # Bake only the local strata here. Moss follows the final slope in game.
    mesh.materials.clear()
    palette = {}
    for f in mesh.polygons:
        f.use_smooth = True
        x,y,z = f.center
        stratum = noise((x*.155, y*.21, z*.26))
        value = 82+round(7.*stratum)
        tint = f"48_{value}_{value+2}_{value+4}"
        if tint not in palette:
            palette[tint] = len(palette)
            mesh.materials.append(bpy.data.materials.get(tint) or bpy.data.materials.new(tint))
        f.material_index = palette[tint]


def build():
    kit = {}
    for name, seed, courses, dip, lean, erosion, phase, faces in (
            ("ValeCragA", 1351, (3,5), .23, -.14, 1353, 135.1, 14200),
            ("ValeCragB", 2966, (5,8), -.45, .16, 2970, 296.55, 15500),
            ("ValeCragC", 247, (1,3), .51, -.27, 247, 24.7, 12900)):
        obj = bedrock(Random(seed), courses).finish(name)
        shell(obj)
        # Blender's vector noise has its own seed, independent of Random.
        seed_set(erosion)
        weather(obj.data, dip, lean, phase)
        dress(obj, faces)
        kit[name] = [obj]
    return kit
