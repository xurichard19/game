"""Radial deposits pressed against the knight's plate in its local coordinates."""
from math import ceil, cos, sin, sqrt, tau
from random import Random

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def _surface(knight):
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    local = knight.matrix_world.inverted()
    vertices, polygons = [], []
    for ob in knight.children_recursive:
        if ob.type != 'MESH' or not ob.name.startswith(
                ('Sabatons', 'Greave', 'Ankle', 'Poleyn', 'Backstrap', 'Welt', 'Outsole')):
            continue
        ev = ob.evaluated_get(deps)
        mat = local @ ev.matrix_world
        offset = len(vertices)
        vertices.extend(mat @ v.co for v in ev.data.vertices)
        polygons.extend(tuple(offset + j for j in p.vertices) for p in ev.data.polygons)
    return BVHTree.FromPolygons(vertices, polygons)


def clods(knight, earth):
    tree = _surface(knight)
    rng = Random(19413)
    rand, choose = rng.random, rng.uniform
    vertices, faces, charts = [], [], []

    def deposit(hit, radius):
        p, n, _, _ = hit
        if p is None or p.z < .009 or p.z > .61:
            return
        major = n.orthogonal().normalized()
        angle = choose(0, tau)
        u = major * cos(angle) + n.cross(major) * sin(angle)
        v = n.cross(u) * choose(.52, 1.14)
        count = 17 if radius > .004 else 8
        high = min(.0036, radius * choose(.22, .56))
        phase = choose(0, tau)
        dirs = []
        for j in range(count):
            a = (j + choose(-.16, .16)) * tau / count
            r = radius * choose(.70, 1.18) * (1 + .19*sin(3*a + phase) + .10*sin(5*a - phase))
            dirs.append((u*cos(a) + v*sin(a)) * r)

        # Reproject along the central normal so crests and fluting survive.
        # Discard patches straddling the free edge of an articulated plate.
        rings = []
        for scale, h in ((.54, .85), (1., .10), (.88, -.44)):
            strip = []
            for direction in dirs:
                x = p + direction * scale
                if radius > .0024:
                    reach = radius * .66
                    q, _, _, _ = tree.ray_cast(x + n*reach, -n, reach*2)
                    if q is None:
                        return
                    x = q
                strip.append(x + n*(high*h*choose(.73, 1.24)))
            rings.append(strip)
        start = len(vertices)
        charts.append(count)
        vertices.append(p + n*high)
        for row in rings:
            vertices.extend(row)
        bottom = len(vertices)
        vertices.append(p - n*high*.6)
        for i in range(count):
            a, b = start + 1 + i, start + 1 + (i+1)%count
            faces.append((start, a, b))
            for _ in range(2):
                faces.append((a, a+count, b+count, b))
                a, b = a+count, b+count
            faces.append((bottom, b, a))

    for s in (-1, 1):
        for i in range(146 if s < 0 else 113):
            theta = choose(-2.97, 2.97) if rand() < .46 else choose(-1.52, 1.52)
            if i % 3 == 0:
                # Cast toward the instep, including the rolled toe margin.
                l = choose(-.063, .253)
                rot = .171 + .064*s
                target = Vector((s*(.161 + l*sin(rot)), .057*s - l*cos(rot), choose(.011, .043)))
                aim = Vector((sin(theta), -cos(theta)*.5, choose(-.12, 1.45))).normalized()
            else:
                z = .026 + .55*rand()**2.15
                target = Vector((s*(.163 - .04*z), .057*s*(1 - z*.79) - z*.04, z))
                aim = Vector((sin(theta), -cos(theta), choose(-.12, .33))).normalized()
            hit = tree.ray_cast(target + aim*.176, -aim, .185)
            p, n = hit[:2]
            if p is None or n.dot(aim) < .26:
                continue
            size = (.0021 + .013*rand()**2.6)*(1 - .93*p.z)
            deposit(hit, size)
            # Small scattered satellites along the direction of each splash.
            for j in range(rng.randrange(2, 9)):
                jitter = Vector((choose(-1, 1), choose(-1, 1), choose(-.7, 2.2)))
                q = p + jitter*choose(.005, .026)
                deposit(tree.ray_cast(q + aim*.045, -aim, .09),
                        min(.0044, size*choose(.08, .56)) + .00042)

    data = bpy.data.meshes.new('Greywater | clay spatters')
    data.from_pydata(vertices, [], faces)
    # Separate the visible cap and buried underside at the widest ring.
    # A regular atlas leaves room between droplets for baking.
    uv = data.uv_layers.new(name='Loam')
    width = ceil(sqrt(2*len(charts)))
    coords = []
    for index, count in enumerate(charts):
        def pt(j, r, back=False):
            cell = 2*index+int(back)
            a = (-1 if back else 1) * tau*j/count
            return ((cell%width+.5+r*cos(a))/width, (cell//width+.5+r*sin(a))/width)
        for i in range(count):
            j = (i+1)%count
            coords.extend((pt(0,0), pt(i,.23), pt(j,.23)))
            coords.extend((pt(i,.23), pt(i,.46), pt(j,.46), pt(j,.23)))
            coords.extend((pt(i,.46,True), pt(i,.32,True), pt(j,.32,True), pt(j,.46,True)))
            coords.extend((pt(0,0,True), pt(j,.32,True), pt(i,.32,True)))
    uv.uv.foreach_set('vector', [value for pair in coords for value in pair])
    data.materials.append(earth)
    data.update()
    for face in data.polygons:
        face.use_smooth = True
    ob = bpy.data.objects.new(data.name, data)
    knight.users_collection[0].objects.link(ob)
    ob.parent = knight
    return ob
