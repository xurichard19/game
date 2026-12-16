"""Blackthorn forest kit. Run Blender -b --factory-startup -P Tools/Conifers.py -- bake
to render the alpha-tested bough used in the forest material. build() assembles four
16 m trees from the Poly Haven fir_tree_01 trunk scans and layered branch fans.
The downloaded glTF serves as vertex data only. No third-party code is evaluated.
"""
from math import atan2, cos, sin, tau
from pathlib import Path
from random import Random
import json
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent / "Saved/Dev"
SOURCE = ROOT / "ForestSources/fir_tree_01"
ATLAS = ROOT / "Silva/PineBranch.png"
Z = Vector((0,0,1))


def mesh(name, verts, faces, uvs, material):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    data.materials.append(material)
    if len(uvs):
        uv = data.uv_layers.new(name="UVMap")
        indices = np.empty(len(data.loops), dtype=np.int32)
        data.loops.foreach_get("vertex_index", indices)
        uv.data.foreach_set("uv", np.asarray(uvs, np.float32)[indices].ravel())
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    return obj


def sprig_material():
    # The emission shader captures true albedo without baking directional sun onto the tree.
    mat = bpy.data.materials.new("FirSpraySource")
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    node = tree.nodes.new
    link = tree.links.new
    col = node("ShaderNodeTexImage")
    mask = node("ShaderNodeTexImage")
    for n, part in [(col, "diff"), (mask, "alpha")]:
        n.image = bpy.data.images.load(str(SOURCE / f"textures/fir_tree_01_twig_{part}_2k.jpg"))
    mask.image.colorspace_settings.name = 'Non-Color'
    opacity = node("ShaderNodeMath")
    opacity.operation = 'GREATER_THAN'
    opacity.inputs[1].default_value = .36
    link(mask.outputs[0], opacity.inputs[0])
    mix = node("ShaderNodeMixShader")
    emission = node("ShaderNodeEmission")
    position = node("ShaderNodeNewGeometry")
    value = node("ShaderNodeSeparateXYZ")
    strength = node("ShaderNodeMapRange")
    strength.inputs[1].default_value = 0.
    strength.inputs[2].default_value = .7
    strength.inputs[3].default_value = .52
    strength.inputs[4].default_value = 1.39
    link(position.outputs[0], value.inputs[0])
    link(value.outputs[2], strength.inputs[0])
    link(strength.outputs[0], emission.inputs[1])
    link(col.outputs[0], emission.inputs[0])
    link(opacity.outputs[0], mix.inputs[0])
    link(node("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
    link(emission.outputs[0], mix.inputs[2])
    link(mix.outputs[0], node("ShaderNodeOutputMaterial").inputs[0])
    return mat


def bake():
    """Render an overlapping spray of scanned fir twigs as a single cutout."""
    ATLAS.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rng = Random(121049)
    rand = rng.uniform
    verts, faces, uvs = [], [], []
    # Isolated sprays in the original fir needle atlas, in top-down pixel coordinates.
    patches = [(146,201,337,399,245), (309,227,501,429,404),
               (88,14,231,162,156), (323,11,497,192,414)]
    layer = 0

    def blade(root, reach, width, patch):
        nonlocal layer
        layer += 1
        x,y,xx,yy,base = patch
        p = root + Z * (.0013*layer)
        v = Vector((reach.y, -reach.x, 0)).normalized() * width
        if rng.random() < .5:
            v *= -1
        i = len(verts)
        a = (base-x)/(xx-x)
        verts.extend([p-a*v, p+(1-a)*v, p+reach+(1-a)*v, p+reach-a*v])
        faces.append((i,i+1,i+2,i+3))
        uvs.extend([(u/512,1-v/512) for u,v in ((x,yy),(xx,yy),(xx,y),(x,y))])

    def shoot(p, end, size, n):
        axis = end - p
        side = Vector((axis.y, -axis.x, 0)).normalized()
        along = axis.normalized()
        blade(p, axis, size*.052, (22,32,53,457,37))
        for j in range(n):
            t = .018 + j*.88/n
            a = -1 if j%2 else 1
            length = size * rand(.69,1.18) * (1.-.56*t)
            angle = rand(.36,1.14)*(1.-t*.33)
            u = (along*cos(angle)+side*a*sin(angle))*length
            blade(p+axis*t, u, length*rand(.59,1.02), rng.choice(patches))
        blade(end-along*size*.37,along*size*.82,size*.67,rng.choice(patches[:2]))

    # Whorled side sprays thin out and turn toward a slightly windswept terminal bud.
    start = Vector((.49,.018,0))
    end = Vector((.513,.911,0))
    blade(start,end-start,.008,(14,50,48,428,29))
    for j in range(23):
        f = j/23.
        pt = start.lerp(end,.03+.9*f)
        spread = rand(.225,.33)*(1.-.76*f**1.5)
        sign = 1 if j%2 else -1
        rise = rand(.088,.21)*(1.-f*.27)
        central = pt+Vector((sign*spread,rise,0))
        twig = rand(.113,.162)*(1.-.39*f)
        shoot(pt,central,twig,12)
        if j%3!=0:
            shoot(pt,pt+Vector((sign*spread*.54,rise+rand(.02,.08),0)),twig*.89,8)
    shoot(start,end,.13,20)
    mesh("ScannedNeedleSpray",verts,faces,uvs,sprig_material())
    cam = bpy.data.cameras.new("AtlasCamera")
    cam.type = 'ORTHO'
    cam.ortho_scale = 1.120
    camera = bpy.data.objects.new("AtlasCamera",cam)
    bpy.context.collection.objects.link(camera)
    scene.camera = camera
    camera.location = (.5,.525,4.)
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 4
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 0
    scene.cycles.transparent_max_bounces = 64
    scene.cycles.pixel_filter_type = 'BOX'
    scene.render.resolution_x = scene.render.resolution_y = 2048
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.film_transparent = True
    scene.view_settings.view_transform = 'Standard'
    scene.render.filepath = str(ATLAS)
    bpy.ops.render.render(write_still=True)
    print('Baked',ATLAS)


if __name__ == "__main__" and 'bake' in sys.argv:
    bake()


class Source:
    """Read only the required vertex streams of a validated Poly Haven glTF.

    Memory mapping avoids importing 6.7 million twig triangles and all the
    material node trees just to work with two trunk scans.
    """
    def __init__(self):
        self.model = json.loads((SOURCE/"fir_tree_01_2k.gltf").read_text("utf-8"))
        self.file = SOURCE / "fir_tree_01.bin"

    def read(self, accessor):
        a = self.model["accessors"][accessor]
        view = self.model["bufferViews"][a["bufferView"]]
        offset = view.get("byteOffset",0)+a.get("byteOffset",0)
        dtype = {5126:"<f4",5125:"<u4",5123:"<u2"}[a["componentType"]]
        channels = {"VEC2":2,"VEC3":3,"SCALAR":1}[a["type"]]
        return np.memmap(self.file, mode='r', offset=offset, dtype=dtype,
                         shape=(a["count"],channels))

    def part(self, variant, label):
        src = self.model["meshes"][variant]["primitives"]
        p = next(i for i in src if self.model["materials"][i["material"]]["name"].startswith("fir_tree_01_"+label))
        attrib = p["attributes"]
        verts = self.read(attrib["POSITION"])[:,[0,2,1]].copy()
        verts[:,1] *= -1 # glTF y-up to Blender z-up
        tris = self.read(p["indices"]).reshape((-1,3))
        uvs = self.read(attrib["TEXCOORD_0"]).copy()
        uvs[:,1] = 1.-uvs[:,1]
        return verts,tris,uvs



    def primary_limbs(self, variant):
        # The scan stores every bough and its secondary shoots as disjoint tubes.
        # Union the connected components then sample the centre at each UV ring.
        verts, faces, uv = self.part(variant, "bark")
        key = np.arange(len(verts))
        for _ in range(20):
            minimum = key[faces].min(axis=1)
            np.minimum.at(key,faces,minimum[:,None])
            if np.array_equal(key,key[key]):
                break
            key = key[key]
        for k in np.unique(key):
            group = key == k
            idx = uv[group,0]
            if len(idx) < 10:
                continue
            ring = [Vector(verts[group][idx==u].mean(axis=0)) for u in np.unique(idx)]
            if len(ring)<2:
                continue
            x,y,z = ring[0]
            if (ring[0]-ring[-1]).length > .13:
                yield ring




def material(name):
    return bpy.data.materials.get(name) or bpy.data.materials.new(name)


def simplify(obj, goal):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.00003)
    bm.to_mesh(obj.data)
    bm.free()
    mod = obj.modifiers.new("Retain trunk silhouette", 'DECIMATE')
    mod.ratio = min(1., goal / len(obj.data.polygons))
    mod.use_collapse_triangulate = True
    graph = bpy.context.evaluated_depsgraph_get()
    result = bpy.data.meshes.new_from_object(obj.evaluated_get(graph))
    old = obj.data
    obj.modifiers.clear()
    obj.data = result
    bpy.data.meshes.remove(old)
    for face in obj.data.polygons:
        face.use_smooth = True
    return obj


def wrap_bark(data, centre):
    """Wrap a continuous bark scan from the flared roots to the leader.

    The original upper stem islands sample streaks in the trunk atlas padding,
    especially after simplification. Use the branches' tiling scan on these
    faces, with one full turn around the local axis and the grain running up.
    """
    layers = data.uv_layers.active.data
    turns, heights = [], []
    for v in data.vertices:
        radial = v.co - centre(v.co.z)
        turns.append(.5 + atan2(radial.y, radial.x)/tau)
        # Account for the longer run down the flare of the root collar.
        flare = max(0., radial.length-.22)*max(0.,1.-v.co.z/1.44)
        heights.append((v.co.z-.45*flare)*.73)
    for face in data.polygons:
        start = turns[face.vertices[0]]
        for loop in face.loop_indices:
            i = data.loops[loop].vertex_index
            # Unwrap on the short arc across the seam, per corner.
            u = turns[i] + round(start - turns[i])
            layers[loop].uv = (u, heights[i])


class Plantation:
    def __init__(self,source,variant):
        self.index = variant
        self.trunk, self.tri, self.uv = source.part(variant, "trunk")
        self.stubs = source.part(variant,"dead_branches")
        self.top = float(self.trunk[:,2].max())
        self.length_scale = 15.14 / self.top
        self.samples = np.arange(1.85,self.top+.02,.285)
        sections=[]
        for h in self.samples:
            points = self.trunk[abs(self.trunk[:,2]-h)<.26,:2]
            sections.append(Vector(points.mean(axis=0)))
        self.centres = sections
        self.limbs = []
        for path in source.primary_limbs(variant):
            p = path[0]
            if (self.axis(p.z).xy-p.xy).length < .088:
                self.limbs.append(path)
        print("Usable primary boughs",variant,len(self.limbs))

    def axis(self,z):
        n = min(len(self.samples)-1.0001,max(0.,(z-self.samples[0])/.285))
        i = int(n)
        x,y = self.centres[i].lerp(self.centres[i+1],n-i)
        return Vector((x,y,z))

    def make(self,name,seed,spread,stock,sweep,low,high,fill):
        rng = Random(seed)
        rand = rng.uniform
        scale = self.length_scale
        def warp(p):
            x,y,z = p
            t = z / self.top
            return Vector((x*stock+sweep*t*t, y*stock-.35*sweep*t*t, z*scale))
        def warped(v):
            a = v.copy()
            a[:,:2] *= stock
            t = a[:,2] / self.top
            a[:,0] += sweep*t*t
            a[:,1] -= sweep*.35*t*t
            a[:,2] *= scale
            return a

        # Roll the flat edge of the scan under the hillside so the base
        # forms distinct roots instead of a floating disc on steep slopes.
        bole = warped(self.trunk)
        radius = np.linalg.norm(bole[:,:2],axis=1)
        taper = np.clip((radius-.25)/.68,0.,1.)**1.2
        bole[:,2] -= taper*np.clip(1.-bole[:,2]/.67,0.,1.)*.87
        trunk = mesh(name+"_trunk",bole.tolist(),self.tri.tolist(),self.uv,material("FirBark"))
        simplify(trunk,1120)
        wrap_bark(trunk.data, lambda h: warp(self.axis(h/scale)))
        vs,ts,uvs = self.stubs
        stubs = mesh(name+"_deadwood",warped(vs).tolist(),ts.tolist(),uvs,material("FirBark"))
        simplify(stubs,610)
        wood, tubes, wooduv, sprigs, strips, coords = [],[],[],[],[],[]

        def stem(path,diameter):
            p0 = path[0]
            theta = rand(0.,1.)
            for i,p in enumerate(path):
                t = i / (len(path)-1)
                direction = (path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
                up = Z.cross(direction).normalized()
                other = direction.cross(up).normalized()
                radius = .5 * diameter * (1.-.94*t)
                base = len(wood)
                for j in range(3):
                    u = j/3.
                    a = tau*u+theta
                    wood.append(p + (up*cos(a)+other*sin(a))*radius)
                    wooduv.append((.2*(p-p0).length,.22+u*.64))
                if i:
                    for j in range(3):
                        x = base+j
                        y = base+(j+1)%3
                        tubes.append((x-3,y-3,y,x))

        def spray(p,vec,tilt,width,curve):
            axis = vec.normalized()
            side = axis.cross(Z).normalized()
            if side.length<.1:
                side = Vector((1,0,0))
            up = side.cross(axis).normalized()
            across = (side*cos(tilt)+up*sin(tilt))*(width*.5)
            match = up*cos(tilt)-side*sin(tilt)
            # Let a narrow cross-section sag and twist independently of the stem.
            root = p-vec*.05
            halfway = root+vec*.52+up*curve
            turn = match*(width*rand(-.18,.18))
            tip = root+vec
            idx = len(sprigs)
            # Trim the two planes to the baked spray at each V row. The same
            # fractions in UV and model space keep the needles at their
            # original scale, with about half the area testing empty alpha.
            flip = rng.choice((1,-1))
            for at,lateral,v,span in ((root,across,0.,.62),
                                      (halfway,across,.52,.67),
                                      (tip,across+turn,1.,.18)):
                sprigs.extend((at-lateral*span,at+lateral*span))
                coords.extend(((.5-.5*span*flip,v),(.5+.5*span*flip,v)))
            strips.extend(((idx,idx+1,idx+3,idx+2),(idx+2,idx+3,idx+5,idx+4)))

        # The exposed side of a leaning pine loses its long lateral shoots.
        # Apply the same bias to scanned and generated whorls, strongest
        # high in the crown, without moving any bough away from its socket.
        def branch_shape(points):
            base = points[0]
            ray = points[-1]-base
            lee = (ray.x-.35*ray.y)/max(.05,ray.length)
            wind = min(1.,base.z/11.)*max(0.,-sweep*lee)
            reach = 1.-.42*wind
            result = [base]
            for p in points[1:]:
                d = p-base
                result.append(base+Vector((d.x*reach,d.y*reach,d.z-.27*wind*d.length)))
            return result

        limbs = list(self.limbs)
        if len(limbs)>92:
            limbs = rng.sample(limbs,92)
        for path in limbs:
            origin = self.axis(path[0].z)
            q = warp(origin)
            span = spread * rand(.84,1.15)
            # Preserve each scanned bough's inclination but thicken the trunk
            # independently of tree height and create a genuinely varied crown.
            points = [q+Vector((d.x*span,d.y*span,d.z*scale)) for d in
                      (u-path[0] for u in path)]
            if q.z>15.19:
                continue
            axis = (points[-1]-points[0]).normalized()
            points[0] -= axis*.021
            if q.z>14.5:
                points = [Vector((p.x,p.y,min(p.z,15.66))) for p in points]
            self.bough(branch_shape(points),stem,spray,rng,high)
        for i in range(fill):
            t = (i+rand(.03,.96)) / fill
            a = i*2.39996+rand(-.55,.55)
            d = Vector((cos(a),sin(a),0))
            u = d.cross(Z)
            # Give mature crowns a wind-pruned side and younger trees
            # irregular interleaving whorls at mid height.
            h = 7.3+7.3*t+rand(-.2,.2)
            p = warp(self.axis(h/scale))
            length = rand(1.36,2.38)*spread*(1.0-.41*t*t)
            bend = rand(-.47,.13)+.41*t
            branch=[p, p+d*length*.32+Z*(bend-.06),
                    p+d*length*.67+u*rand(-.2,.2)+Z*bend,
                    p+d*length+Z*(bend+.18)]
            self.bough(branch_shape(branch),stem,spray,rng,high)
        # Gaps beneath the crown hold broken, drooping limbs in mature trees.
        # Young trees retain more low growth, with little green on the shaded side.
        for i in range(low):
            t = (i+rand(.1,.9)) / max(low,1)
            h = 2.3+t*5.6+rand(-.27,.27)
            a = i*2.39996+rand(-.28,.28)
            d = Vector((cos(a),sin(a),0))
            u = d.cross(Z)
            length = rand(.98,2.42)*spread*(.68+.47*t)
            p = warp(self.axis(h/scale))
            branch = [p,p+d*(.35*length)-Z*.13,
                      p+d*(.71*length)-Z*rand(.28,.58)+u*.06,
                      p+d*length-Z*rand(.31,.75)-u*.043]
            self.bough(branch_shape(branch),stem,spray,rng,False)
        # Narrow terminal leader. No card should extend above the 16 m reference.
        top = warp(self.axis(self.top))
        stem([top,top+Z*.55,top+Z*.84],.036)
        for i in range(19):
            t=(i+.3)/19.
            a=i*2.4
            d=Vector((cos(a),sin(a),0))
            v = d*rand(.33,.57)*(1.-.77*t)+Z*rand(.26,.39)
            spray(top+Z*(t*.50-.12),v,rand(-1.,1.),.37*(1.-.58*t),-.063)
        spray(top+Z*.38,Z*.5,0.,.27,0.)
        spray(top+Z*.38,Z*.5,1.57,.27,0.)
        limbs = mesh(name+"_limbs",wood,tubes,wooduv,material("FirBark"))
        foliage = mesh(name+"_needles",sprigs,strips,coords,material("Branch"))
        # The trunk and branches share one opaque section at every LOD.
        objects = [trunk,foliage,stubs,limbs]
        zmax = max(v.co.z for ob in objects for v in ob.data.vertices)
        for ob in objects:
            for v in ob.data.vertices:
                v.co.z *= 16. / zmax
            ob.data.update()
        print(name, "triangles", sum(len(ob.data.loop_triangles) for ob in objects))
        return objects

    @staticmethod
    def bough(points,stem,spray,rng,high):
        rand = rng.uniform
        delta = points[-1]-points[0]
        length = delta.length
        if length<.14:
            return
        axis = delta.normalized()
        width = Z.cross(axis).normalized()
        segments = 3 if length>1.55 else 2 if length>.61 else 1
        def at(t):
            v = min(t,.99999)*(len(points)-1)
            j = int(v)
            return points[j].lerp(points[j+1],v-j)
        stem([at(i/segments) for i in range(segments+1)],min(.089,.024+length*.022))
        bulk = min(1.16,.23+.48*length)
        count = max(3,min(12,int(length*(4.78 if high else 4.08)+.8)))
        sag = max(0.,1.-points[0].z/14.)
        for j in range(count):
            sign = 1 if j%2 else -1
            f = .081+.82*(j+rand(.06,.96))/count
            loc = at(f)
            nose = (at(min(.999,f+.14))-loc).normalized()
            pitch = rand(-.32,.21)-sag*rand(.42,1.07)
            if j%4==1:
                pitch = rand(.12,.55)-sag*.39
            vec = (nose*rand(.42,.86)+width*sign*rand(.48,1.1)+Z*pitch).normalized()
            reach = bulk*rand(.78,1.28)*(1.-.36*f)
            spray(loc,vec*reach,rand(-1.,1.)+.43*sign,reach*rand(.75,1.22),-.11*reach)
        tip = at(.77)
        for angle in (rand(-.45,.45),rand(1.18,1.87)):
            spray(tip,((points[-1]-tip).normalized()+Z*rand(.14,.37)).normalized()*bulk*.83,
                  angle,bulk*.69,-.061*bulk)


def build():
    src=Source()
    a,b=Plantation(src,0),Plantation(src,1)
    return {"PineA":a.make("PineA",7377,1.03,1.47,.11,2,False,5),
            "PineB":b.make("PineB",1578,1.14,1.68,-.49,16,True,27),
            "PineC":a.make("PineC",5802,.78,1.29,-1.03,13,False,13),
            "PineD":b.make("PineD",4617,1.32,1.94,.78,31,True,33)}

