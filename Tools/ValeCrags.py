"""Greywater's basalt outcrops, facing +X. The surveyed centre sits in the rock.

Blender welds the joint blocks, cuts fractures at full resolution, then reduces
the eroded shell once. The game only instantiates the resulting surface.
"""
from math import cos, sin, tau
from os import environ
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


def shell(obj, voxel=.092):
    # Unite the individual pieces so neither seams nor orphaned fragments
    # can show when looking up from directly under a ledge.
    bpy.context.view_layer.objects.active = obj
    obj.data.remesh_voxel_size = voxel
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


def dress(obj, count, voxel=.092, keep=False):
    # Resample after displacement to fuse crossing lips of the deepest joints.
    shell(obj, voxel)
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
    # The keep's foundation shares its datum with the lowered postern.
    # Only freestanding, instanced valley crags use normalised dimensions.
    if not keep:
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
        tint = f"{79 if keep else 48}_{value}_{value+2}_{value+4}"
        if tint not in palette:
            palette[tint] = len(palette)
            mesh.materials.append(bpy.data.materials.get(tint) or bpy.data.materials.new(tint))
        f.material_index = palette[tint]


def split_plate(rim, centre, neighbours):
    """Clip one polygonal column from the same footprint as its neighbours."""
    x, y = centre
    for a, b in neighbours:
        if (a, b) == centre:
            continue
        nx, ny = a-x, b-y
        limit = .5*(nx*(a+x)+ny*(b+y))
        out = []
        p = rim[-1]
        d = p[0]*nx+p[1]*ny-limit
        for q in rim:
            e = q[0]*nx+q[1]*ny-limit
            if (d < 0) != (e < 0):
                t = d/(d-e)
                out.append((p[0]+t*(q[0]-p[0]), p[1]+t*(q[1]-p[1])))
            if e < 0:
                out.append(q)
            p, d = q, e
        rim = out
    return rim


def fracture(m, rng, rim, height, dip, rake, loose=False):
    # A narrow joint penetrates the whole block. Open it at the crown,
    # where erosion has undercut the exposed lip and chipped the arris.
    cx = sum(x for x, y in rim)/len(rim)
    cy = sum(y for x, y in rim)/len(rim)
    root = -.43 if not loose else -.32
    profile = ((root, .72), (-.09, .97), (.39, .94), (.71, .98), (.91, .85), (1., .58))
    rings = []
    chips = [rng.uniform(.57, 1.3) for p in rim]
    for z, scale in profile:
        ring = []
        for (x, y), chip in zip(rim, chips):
            spread = 1.-(1.-scale)*chip*rng.uniform(.82, 1.13)
            u, v = cx+(x-cx)*spread, cy+(y-cy)*spread
            cap = max(.04 if loose else .13, height-dip*v+rake*(u-cx))
            h = z if z < 0. else cap*(z+rng.uniform(-.045, .045))
            ring.append((u, v, h))
        rings.append(ring)
    shade = rng.randrange(81, 102)
    m.loft(rings, f"48_{shade}_{shade+2}_{shade+4}")


def shelf(seed, stepped):
    """Two metre edge of a lava flow. +X follows strike, +Y runs uphill."""
    rng = Random(seed)
    m = Carving()
    rim = ((-1.08,-.14), (-.85,-.47), (-.22,-.61), (.63,-.55), (1.09,-.23),
           (.99,.21), (.41,.51), (-.54,.47), (-.97,.31))
    # The second shelf retains a high rear bench behind a broken lip.
    rows = ((-.37,5), (.03,4), (.29,3)) if stepped else ((-.32,4), (-.01,5), (.23,4))
    centres = [((i/(count-1)-.5)*(1.51 if y < 0 else 1.29)+rng.uniform(-.057,.057),
                y+rng.uniform(-.065,.065)) for y, count in rows for i in range(count)]
    for x, y in centres:
        cell = split_plate(rim, (x,y), centres)
        crown = (.35 if y < -.18 else .72) if stepped else .58
        crown += rng.uniform(-.105,.115)-.17*x*x
        fracture(m, rng, cell, crown, rng.uniform(.51,.86), rng.uniform(-.23,.23))
    return m


def spall():
    """Single instanced fan of angular rockfall, each chip rooted below datum."""
    rng = Random(713)
    m = Carving()
    for x, y, r in ((-.09,.11,.34), (.48,.17,.23), (-.61,.21,.19), (-.52,-.24,.21),
                    (.21,-.29,.15), (.64,-.24,.11), (-.79,-.44,.085), (.49,-.52,.092),
                    (.86,-.35,.067), (-.21,-.51,.074), (-.84,.09,.062), (.05,-.59,.058)):
        n = rng.randrange(5, 8)
        spin = rng.uniform(0., tau)
        angles = [spin+tau*(i+rng.uniform(-.2,.2))/n for i in range(n)]
        rim = [(x+r*cos(a), y+r*.87*sin(a)) for a in angles]
        fracture(m, rng, rim, r*rng.uniform(1.39,1.88), 0., rng.uniform(-.46,.46), True)
    return m


def build():
    kit = {name:[stone.finish(name)] for name, stone in (
        ("ValeShelfA", shelf(571, False)), ("ValeShelfB", shelf(1123, True)),
        ("ValeSpall", spall()))}
    if environ.get("BLACKTHORN_SHELVES_ONLY") == "1":
        return kit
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
