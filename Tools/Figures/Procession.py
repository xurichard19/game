"""Assemble the six editable High Wynd sculpts at a shared floor and scale."""
import bpy as b
from pathlib import Path
from math import pi, radians, sin, cos
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from random import Random
import sys

out = Path.cwd() / 'docs/design/characters'
b.ops.wm.open_mainfile(filepath=str(out / 'Stature.blend'))
sc = b.context.scene
b.context.preferences.filepaths.save_version = 0
pair = [sc.collection.children[n] for n in ('I   Knight', 'II   Sorcerer')]
with b.data.libraries.load(str(out / 'Figures-v5.blend'), link=False) as (_, dest):
    dest.collections = ['I   Benediction', 'II   Lament', 'III   The Watchman',
                        'IV   The Watchman | Wynd']
others = dest.collections
for col in others:
    sc.collection.children.link(col)
    for ob in col.objects:
        if ob.name.startswith('Jamb'):
            ob.hide_render = ob.hide_viewport = True

# The ground plane, crest, outer hood seam and highest strand are the
# reference landmarks. Retain the same body size in both poses of each actor.
angels = 2.40 / 1.636229
ripper = 1.95 / 1.7390894
layout = [
    ('ValeBenediction', others[0], -3.015, angels),
    ('ValeLament', others[1], -1.345, angels),
    ('ValeKnight', pair[0], .065, 1.88 / 1.9811941),
    ('ValeSorcerer', pair[1], 1.085, 1.85 / 2.0112047),
    ('ValeWatchman', others[2], 2.075, ripper),
    ('ValeWatcher', others[3], 3.175, ripper),
]
roots = {}
for name, col, x, size in layout:
    root = next(o for o in col.objects if not o.parent)
    root.location = (x, 0, 0)
    root.scale = (size,) * 3
    root.rotation_euler.z = 0
    root['Model'] = name
    roots[name] = root
b.context.view_layer.update()


def darker(m, rgb, spec):
    old = m.diffuse_color[:3]
    m.diffuse_color = (*rgb, 1)
    # Retain the woven albedo variation and original pore/bump network.
    for node in m.node_tree.nodes:
        if node.type != 'VALTORGB':
            continue
        stops = node.color_ramp.elements
        if max(stops[-1].color[:3]) > .25:
            continue
        for stop in stops:
            stop.color = (*(c * target / start for c, target, start in
                            zip(stop.color, rgb, old)), 1)
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Specular IOR Level'].default_value = spec
    return p


def earth_group():
    g = b.data.node_groups.new('High Wynd | peat and road salt', 'ShaderNodeTree')
    g.interface.new_socket(name='Cloth', in_out='INPUT', socket_type='NodeSocketColor')
    g.interface.new_socket(name='Cuff', in_out='INPUT', socket_type='NodeSocketFloat')
    g.interface.new_socket(name='Colour', in_out='OUTPUT', socket_type='NodeSocketColor')
    n, link = g.nodes, g.links.new
    def node(kind, x, y):
        o = n.new(kind)
        o.location = (x, y)
        return o
    def feed(i, v):
        if isinstance(v, (tuple, float)):
            i.default_value = v
        else:
            link(v, i)
    def op(kind, a, d, x, y):
        t = node('ShaderNodeMath', x, y)
        t.operation = kind
        feed(t.inputs[0], a)
        feed(t.inputs[1], d)
        return t.outputs[0]
    def mix(a, d, mask, x, y):
        t = node('ShaderNodeMixRGB', x, y)
        for i, v in enumerate((mask, a, d)):
            feed(t.inputs[i], v)
        return t.outputs[0]
    def fade(socket, lo, hi, x, y):
        r = node('ShaderNodeValToRGB', x, y)
        for stop, v in zip(r.color_ramp.elements, (lo, hi)):
            stop.position = v
        link(socket, r.inputs[0])
        return r.outputs[0]
    src = node('NodeGroupInput', -1100, 760)
    tex = node('ShaderNodeTexCoord', -1750, 60)
    tex.object = roots['ValeSorcerer']
    def dirt(freq, y):
        t = node('ShaderNodeTexNoise', -1460, y)
        link(tex.outputs['Object'], t.inputs['Vector'])
        t.inputs['Scale'].default_value = freq
        t.inputs['Detail'].default_value = 5
        t.inputs['Roughness'].default_value = .69
        return t.outputs[0]
    dust, spots, grit = dirt(5.6, 640), dirt(41, 270), dirt(293, -100)
    h = node('ShaderNodeSeparateXYZ', -1420, -560)
    link(tex.outputs['Object'], h.inputs[0])
    z = h.outputs['Z']
    d = mix(mix(dust, spots, .38, -1160, 310), grit, .23, -970, 310)
    wet = op('SUBTRACT', d, op('MULTIPLY', z, .36, -1150, -530), -750, -330)
    smear = fade(wet, .336, .49, -505, -350)
    marks = fade(d, .533, .638, -480, 114)
    trace = op('ADD', .49, op('MULTIPLY', src.outputs['Cuff'], .41, -571, 710), -314, 710)
    mud = op('MAXIMUM', smear, op('MULTIPLY', marks, trace, 10, 424), 221, 70)
    clay = mix((.009, .005, .003, 1), (.111, .066, .036, 1),
               fade(spots, .346, .70, -615, -716), 184, -378)
    colour = mix(src.outputs['Cloth'], clay, mud, 463, 250)
    link(colour, node('NodeGroupOutput', 740, 195).inputs[0])
    return g


earth = earth_group()
for name, colour in [('Damson', (.010, .003, .015)),
                     ('Logwood velvet', (.022, .0054, .034)),
                     ('Aubergine damask', (.044, .013, .047))]:
    m = b.data.materials[name]
    p = darker(m, colour, .16)
    p.inputs['Sheen Weight'].default_value = .085
    p.inputs['Sheen Tint'].default_value = (*(c**.38 for c in colour), 1)
    t = m.node_tree
    q = t.nodes.new('ShaderNodeGroup')
    q.node_tree = earth
    q.location = (415, 550)
    q.inputs['Cuff'].default_value = float(name == 'Aubergine damask')
    t.links.new(p.inputs['Base Color'].links[0].from_socket, q.inputs[0])
    t.links.new(q.outputs[0], p.inputs['Base Color'])
    p.location.x = 686
    t.nodes['Material Output'].location.x = 1012

for name, colour in [('Chestnut', (.006, .0029, .0018)), ('Strays', (.016, .0068, .0031))]:
    p = darker(b.data.materials[name], colour, .135)
    p.inputs['Roughness'].default_value = .62


def crown(col):
    # Fit dark, overlapping locks to the actual scalp. Work in head space so
    # the part and the widow's peak follow the tilt in the second pose.
    head = next(o for o in col.objects if o.name.startswith('Visage'))
    scalp = BVHTree.FromObject(head, b.context.evaluated_depsgraph_get())
    rng = Random(734)
    origin = Vector((0, -.048, 0))
    cu = b.data.curves.new('Swept crown', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = .00242
    cu.bevel_resolution = 2
    cu.use_fill_caps = True
    cu.materials.append(b.data.materials['Chestnut'])
    cu.materials.append(b.data.materials['Strays'])
    for i in range(212):
        angle = 2*pi*(i+rng.uniform(-.22,.22))/212-pi
        side = min(1., max(0., (abs(angle)-.52)/.63))
        side = side*side*(3.-2.*side)
        end = radians(58 + 5*cos(angle*6) + 35*side + rng.uniform(-3,3))
        wave = rng.random()*2*pi
        height = rng.uniform(.0035,.009)
        radius = rng.uniform(.77,1.21)
        strand = cu.splines.new('POLY')
        strand.material_index = int(i%13 == 0)
        strand.points.add(20)
        for j, point in enumerate(strand.points):
            t = j/20
            a = angle + .39*(1-t) + .022*sin(8*t+wave)
            phi = end*t
            direction = Vector((sin(phi)*sin(a), -sin(phi)*cos(a), cos(phi)))
            hit = scalp.ray_cast(origin, direction, .24)[0]
            if hit is None:
                hit = origin + .086*direction
            thick = height*(.52+.48*sin(t*pi))+.0008*sin(11*t+wave)
            pos = hit + direction*thick
            point.co = (*pos, 1)
            point.radius = radius*min(.025+6*t, 1., .035+6*(1-t))
    obj = b.data.objects.new('Swept crown', cu)
    col.objects.link(obj)
    obj.parent = head.parent


for col in others[2:]:
    crown(col)

# A level orthographic camera is a height reference, independent of the
# perspective and sloping stones in the in-game review.
cam = b.data.objects['Regalia']
cam.name = 'High Wynd | heights'
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 7.82
cam.location = (-.045, -9, 1.26)
cam.rotation_euler = (pi/2, 0, 0)
sc.camera = cam
for o in list(sc.objects):
    if o.type == 'CAMERA' and o != cam:
        b.data.objects.remove(o, do_unlink=True)
    elif o.type == 'LIGHT':
        o.location.x *= 1.65
        o.location.z *= 1.18
        target = Vector((o.location.x*.5, 0, 1.17))
        o.rotation_euler = (target-o.location).to_track_quat('-Z','Y').to_euler()
        o.data.size *= 1.6
        o.data.energy *= 1.6
sc.render.resolution_x, sc.render.resolution_y = 2560, 1032
sc.render.filepath = '//HighWynd.png'
sc.cycles.samples = 12

def detail_camera(name, position, target, lens):
    data = b.data.cameras.new(name)
    detail = b.data.objects.new(name, data)
    sc.collection.objects.link(detail)
    detail.location = position
    detail.rotation_euler = (Vector(target)-detail.location).to_track_quat('-Z', 'Y').to_euler()
    data.lens = lens
    data.sensor_fit = 'HORIZONTAL'
    return detail

hair = detail_camera('High Wynd | two expressions', (2.465,-2.75,1.78), (2.465,-.08,1.68), 69)
robe = detail_camera('High Wynd | plum and peat', (.385,-3.91,1.34), (1.075,.02,.925), 109)
b.ops.wm.save_as_mainfile(filepath=str(out / 'HighWynd.blend'), compress=True)
if '--render' in sys.argv:
    b.ops.render.render(write_still=True)
if '--details' in sys.argv:
    sc.cycles.samples = 20
    for shot, stem, w, h in [(hair,'WyndHair',1800,870), (robe,'WyndCloth',1080,1800)]:
        for _, col, _, _ in layout:
            col.hide_render = col not in (others[2:] if shot == hair else [pair[1]])
        sc.camera = shot
        sc.render.resolution_x, sc.render.resolution_y = w, h
        sc.render.filepath = '//' + stem + '.png'
        b.ops.render.render(write_still=True)
