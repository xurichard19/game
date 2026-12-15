"""Build the third Greywater Bay study from the saved V2 sculpt.

Blender 5.3 from repository root, with -- --render --gpu for the studio plates.
The rig, master UVs and hoof shells come from ValeHorse.blend. All grooming is local.
"""
import sys
from pathlib import Path
from math import pi, sin, cos
import bpy
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path.cwd()
ART = ROOT / "docs/design/characters"
DRAFT = "--draft" in sys.argv
STEM = "ValeHorse-v3"
OUTPUT = ROOT / "Saved" if DRAFT else ART
rng = np.random.default_rng(89321)
bpy.ops.wm.open_mainfile(filepath=str(ART / "ValeHorse.blend"))
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
group = bpy.data.collections["Greywater Bay"]
group.name = "Greywater Bay | Winter coat"
group.asset_data.description = "Bay horse with surface-bound coat, combed mane, tail, and whiskers"
studio = bpy.data.collections["Studio"]
rig = bpy.data.objects["Horse | Rig"]
body = bpy.data.objects["Horse | Body"]
mesh = body.data
for obj in list(group.objects):
    if obj not in {rig, body} and not obj.name.startswith(("Horse | Sole", "Horse | Coronet", "Horse | Hoof")):
        bpy.data.objects.remove(obj, do_unlink=True)

def sat(x):
    return np.clip(x, 0, 1)

def smooth(x):
    a = sat(x)
    return a*a*(3-2*a)

def ga(x):
    return np.exp(-x*x)

def mix(a, b, t):
    return a+(np.asarray(b)-a)*sat(t)[:, None]

def unit(v):
    return v/np.maximum(1e-10, np.linalg.norm(v, axis=-1, keepdims=True))

def array(data, key, width, dtype=np.float32):
    a = np.empty(len(data)*width, dtype)
    data.foreach_get(key, a)
    return a.reshape(-1, width)

def put(data, key, a, dtype=np.float32):
    data.foreach_set(key, np.ascontiguousarray(a, dtype=dtype).ravel())

def new_node(mat, kind, x, y):
    n = mat.node_tree.nodes.new("ShaderNode"+kind)
    n.location = x, y
    return n

def material(name, color, roughness):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    if not m.node_tree:
        m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = roughness
    return m, p

def detail(m, scale, strength, dist, stretch=(1,1,1)):
    links = m.node_tree.links
    tex = new_node(m, "TexCoord", -1110, -240)
    mult = new_node(m, "VectorMath", -900, -240)
    mult.operation = 'MULTIPLY'
    mult.inputs[1].default_value = stretch
    noise = new_node(m, "TexNoise", -680, -240)
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 3.5
    noise.inputs["Roughness"].default_value = .71
    bump = new_node(m, "Bump", -235, -220)
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = dist
    links.new(tex.outputs["Generated"], mult.inputs[0])
    links.new(mult.outputs[0], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs[0], m.node_tree.nodes.get("Principled BSDF").inputs["Normal"])
    return noise

def node_color(mat, bsdf, attr):
    n = new_node(mat, "Attribute", -420, 160)
    n.attribute_name = attr
    mat.node_tree.links.new(n.outputs[0], bsdf.inputs['Base Color'])

def surface_part(name, vertices, faces, mat, bone="head", colors=None):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.materials.append(mat)
    data.update()
    data.polygons.foreach_set("use_smooth", np.ones(len(data.polygons), dtype=bool))
    if colors is not None:
        color = data.color_attributes.new(name='Iris', type='FLOAT_COLOR', domain='POINT')
        put(color.data, 'color', np.column_stack((colors, np.ones(len(colors)))))
    obj = bpy.data.objects.new(name, data)
    group.objects.link(obj)
    obj.parent = rig
    obj.vertex_groups.new(name=bone).add(list(range(len(vertices))), 1, 'REPLACE')
    obj.modifiers.new('Pose', 'ARMATURE').object = rig
    return obj

# Skull axes and the sloping line between the inner and outer eye corners.
A = np.array([.637,0,.771])
A /= np.linalg.norm(A)
H = np.array([-A[2],0,A[0]])
O = np.array([-1.445,0,1.396])
E = O+.390*A+.041*H
U = np.array([.961,0,.2765])
W = np.array([-U[2],0,U[0]])

def features(P):
    x,y,z = P.T
    t, h = (P-O)@A, (P-O)@H
    u, w = (P-E)@U, (P-E)@W
    # Irregular alar wing curves inward toward the lip.
    a = (t-.046+.24*(h-.05))/.037
    c = (h-.052-.007*a+.009*a*a)/(.019+.003*np.clip(a,-1,1))
    nostril = np.hypot(a,c)
    eye = np.hypot(u/.025, (w-.0015*np.sin(u*105))/.0135)
    lip = h+.029+.009*np.sin(20*t)+.007*ga((t-.008)/.031)
    ear = (z-1.94)/.15
    inside = np.hypot((abs(y)-.076-.032*ear)/.025, (ear-.47)/.475)
    return t,h,u,w,nostril,eye,lip,inside

def refine():
    # Two extra levels only where the lids, lip groove and nostril wings turn.
    bm = bmesh.new()
    bm.from_mesh(mesh)
    for stage in range(2):
        edges = []
        for e in bm.edges:
            x, y, z = e.verts[0].co
            if x > -.947 or z < 1.25:
                continue
            if not stage or x < -1.354 or (abs(x-E[0]) < .075 and abs(z-E[2]) < .064):
                edges.append(e)
        bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True)
    # Fix the tessellation of transition faces while cut points are still
    # collinear, before cheek relief can introduce tiny sliver triangles.
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts)>4],
                          ngon_method='BEAUTY')
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    # This cage is already dense. Using its original UV triangles also avoids
    # subdivision shrinkage between hair roots and the rendered surface.
    body.modifiers.remove(body.modifiers['Finish'])
    body.add_rest_position_attribute = True

def sculpt():
    P = array(mesh.vertices, 'co', 3)
    x,y,z = P.T
    side = np.sign(y)
    t,h,u,w,n,e,lip,ear = features(P)
    face = smooth((-x-.945)*11)
    lateral = face*smooth((abs(y)-.022)*25)
    def band(a,b,dx,dz,k=0):
        return ga((x-a+k*(z-b))/dx)*ga((z-b)/dz)
    # Scapula, triceps, flank hollow, thigh and the two pectorals.
    mass = (.016*band(-.558,1.273,.09,.206,-.58)
          - .008*band(-.475,1.25,.033,.207,-.56)
          + .011*band(-.423,1.072,.069,.144,.23)
          - .009*band(-.526,.99,.029,.077,.35)
          - .019*band(.307,1.174,.054,.177,.66)
          + .012*band(.494,1.227,.11,.184,-.35)
          - .012*band(.716,1.057,.029,.18,-.35)
          + .012*band(.831,1.113,.065,.164,-.14)
          - .009*band(-.79,1.53,.026,.184,.53)
          + .009*band(-.69,1.56,.058,.188,.61))
    mass += .0023*ga((x-.07)/.31)*ga((z-1.16)/.184)*np.cos(68*(x-.41*z*z+.62*z))
    # Fine branching vessels at the cheek, shoulder and forearm.
    for a,b,c,r,k in [(-.596,1.16,.19,.007,-.32),(-.636,1.26,.09,.005,.22),
                      (-.493,.815,.09,.005,-.48),(.48,.993,.128,.006,-.27)]:
        mass += .0029*ga((z-b)/c)*ga((x-a+(z-b)*k+.011*np.sin(43*z)+.004*np.cos(81*z))/r)
    y += side*smooth(abs(y)/.16)*mass
    x += .018*band(-.838,1.083,.081,.143)*ga(y/.046)
    # Glabella, zygomatic arch, tear fossa and cheek.
    planes = (.008*ga((t-.417)/.081)*ga((h+.079)/.061)
             +.007*ga((t-.314)/.087)*ga((h-.005+.04*(t-.31))/.012)
             -.007*ga((t-.251)/.099)*ga((h+.031)/.021)
             +.005*ga((t-.18)/.04)*ga((h-.044)/.037)
             +.002*ga((t-.225)/.092)*ga((h+.034+.065*(t-.215)+.004*np.sin(74*t))/.003))
    y += side*lateral*planes
    socket = -.008*ga(e/1.55)+.0068*ga((e-1.075)/.294)-.0023*ga((e-1.56)/.118)
    socket += .008*ga((w-.029)/.012)*ga((u-.003)/.034)
    socket -= .0018*ga((w+.028+.002*np.cos(94*u))/.002)*ga(u/.024)
    y += side*lateral*socket
    # The nostrils and lips are part of the same continuous surface as the muzzle.
    flare = (.009+.004*np.tanh((h-.047)*80))*ga((n-1.09)/.27)
    flare -= .033*smooth((1.015-n)/.58)+.003*ga((n-1.59)/.13)*smooth((h-.037)*65)
    y += side*lateral*flare
    crease = (-.006*ga(lip/.0026)+.0038*ga((lip+.0065)/.005)+.004*ga((lip-.009)/.007))
    crease *= smooth((.151-t)/.059)*face
    y += side*smooth(abs(y)/.07)*crease
    P -= (crease*smooth((.013-t)/.064))[:,None]*A
    ear_front = smooth((-x-1.063)*42)*smooth((z-1.932)*50)
    ear_front *= smooth((2.088-z)*25)
    x += ear_front*(.022*smooth((1.12-ear)/.8)-.003*ga((ear-1.12)/.18))
    # Dappled coat, cooler shadows at the points, dark skin at the eyelid and nares.
    C = array(mesh.color_attributes['Bay'].data, 'color', 4)[:,:3].copy()
    white = smooth((C[:,2]-.065)*12)
    dapple = (np.sin(87*x+4*np.sin(37*z))*np.cos(54*z+1.8*np.sin(22*y))+
              .65*np.sin(47*x-52*y+31*z)+.5*np.cos(103*x+94*z+11*y))
    C *= (1+.077*dapple+.087*np.cos(x*11+z*19))[:,None]
    C *= mix(np.tile([.655,.598,.568], (len(C),1)), [1,.98,1], white)
    C = mix(C,[.064,.029,.015], face*ga(e/2.8))
    C = mix(C,[.020,.013,.012], lateral*smooth((1.82-e)/.67))
    C = mix(C,[.024,.014,.012], face*smooth((.176-t)/.113)*.77)
    C = mix(C,[.011,.006,.005], lateral*smooth((1.31-n)/.42))
    C = mix(C,[.0016,.0007,.0006], lateral*smooth((1.0-n)/.28))
    C = mix(C,[.004,.002,.001], face*ga(lip/.0032)*smooth((.15-t)/.047))
    C = mix(C,[.034,.016,.009], ear_front*smooth((1.2-ear)/.32))
    C *= (1+rng.normal(0,.062,len(C)))[:,None]
    put(mesh.color_attributes['Bay'].data, 'color', np.column_stack((C,np.ones(len(C)))))
    put(mesh.vertices, 'co', P)
    mesh.update()
    base, p = material('Bay | Hide beneath the winter coat', (.142,.04,.019), .69)
    node_color(base,p,'Bay')
    noise = detail(base, 1180, .39, .00086, (1.25,.37,1.05))
    rough = new_node(base,'MapRange',-390,-660)
    rough.inputs['To Min'].default_value = .37
    rough.inputs['To Max'].default_value = .9
    base.node_tree.links.new(noise.outputs['Fac'], rough.inputs['Value'])
    base.node_tree.links.new(rough.outputs[0], p.inputs['Roughness'])
    mesh.materials[0] = base
    bpy.context.view_layer.update()

refine()
sculpt()
print("Refined body",len(mesh.vertices),flush=True)


# Cycles reads the same strand tint from the curves for all the grooms.
def fibre_material(label, tint, roughness):
    m,p = material(label,tint,roughness)
    nt = m.node_tree
    nt.nodes.remove(p)
    hair = new_node(m,'BsdfHairPrincipled',0,190)
    hair.model = 'CHIANG'
    hair.parametrization = 'COLOR'
    hair.inputs['Roughness'].default_value = roughness
    hair.inputs['Radial Roughness'].default_value = .53
    hair.inputs['Random Roughness'].default_value = .13
    hair.inputs['IOR'].default_value = 1.47
    attr = new_node(m,'Attribute',-460,160)
    attr.attribute_name = 'Fibre'
    info = new_node(m,'HairInfo',-680,-60)
    ramp = new_node(m,'ValToRGB',-470,-85)
    ramp.color_ramp.elements[0].color = (.46,.42,.39,1)
    ramp.color_ramp.elements[1].color = (1,.92,.83,1)
    mod = new_node(m,'MixRGB',-170,170)
    mod.blend_type = 'MULTIPLY'
    mod.inputs[0].default_value = .81
    nt.links.new(info.outputs['Intercept'],ramp.inputs[0])
    nt.links.new(attr.outputs['Vector'],mod.inputs[1])
    nt.links.new(ramp.outputs[0],mod.inputs[2])
    nt.links.new(mod.outputs[0],hair.inputs['Color'])
    nt.links.new(hair.outputs[0],nt.nodes.get('Material Output').inputs['Surface'])
    return m

coatmat = fibre_material("Winter | Chestnut down",(.168,.05,.017),.54)
darkmat = fibre_material("Winter | Charcoal and umber",(.019,.009,.006),.42)
gn = bpy.data.node_groups.new("Winter | Follow the skinned hide",'GeometryNodeTree')
gn.interface.new_socket(name="Curves", in_out='INPUT', socket_type='NodeSocketGeometry')
gn.interface.new_socket(name="Curves", in_out='OUTPUT', socket_type='NodeSocketGeometry')
src = gn.nodes.new('NodeGroupInput')
dst = gn.nodes.new('NodeGroupOutput')
src.location = (-240,0)
dst.location = (240,0)
deform = gn.nodes.new('GeometryNodeDeformCurvesOnSurface')
gn.links.new(src.outputs[0],deform.inputs[0])
gn.links.new(deform.outputs[0],dst.inputs[0])
gn.is_modifier = True

def groom(name, P, radii, color, mat, uv=None, bone=None):
    n,k,_ = P.shape
    data = bpy.data.hair_curves.new(name)
    data.add_curves([k]*n)
    obj = bpy.data.objects.new(name,data)
    group.objects.link(obj)
    data.materials.append(mat)
    put(data.position_data, 'vector', P)
    r = data.attributes.new("radius",'FLOAT','POINT')
    put(r.data,'value',np.broadcast_to(radii,(n,k)))
    c = data.attributes.new("Fibre",'FLOAT_VECTOR','CURVE')
    put(c.data,'vector',np.clip(np.broadcast_to(color,(n,3)),.0003,.95))
    if bone:
        obj.parent = rig
        obj.parent_type = 'BONE'
        obj.parent_bone = bone
        # The Blender bone parent frame is at its tail.
        rest = rig.data.bones[bone].matrix_local.copy()
        rest.translation = rig.data.bones[bone].tail_local
        obj.matrix_parent_inverse = rest.inverted()
    else:
        data.surface = body
        data.surface_uv_map = mesh.uv_layers.active.name
        stamp = data.attributes.new('surface_uv_coordinate','FLOAT2','CURVE')
        put(stamp.data,'vector',uv)
        obj.parent = body
        obj.modifiers.new('Follow hide', 'NODES').node_group = gn
    print(name,n,"fibres",flush=True)
    return obj

def triangle_data():
    mesh.calc_loop_triangles()
    ids = array(mesh.loop_triangles,'vertices',3,np.int32)
    loops = array(mesh.loop_triangles,'loops',3,np.int32)
    xyz = array(mesh.vertices,'co',3)
    return (ids, loops, xyz, array(mesh.vertices,'normal',3),
            array(mesh.uv_layers.active.uv,'vector',2),
            array(mesh.color_attributes['Bay'].data,'color',4)[:,:3])

ids,loops,xyz,normals,uvs,pigment = triangle_data()
tree = BVHTree.FromPolygons(xyz, ids, all_triangles=True)

def project(p, direction):
    pos,normal,i,_ = tree.ray_cast(p,direction)
    if pos is None:
        raise ValueError(f"Missed sculpt at {p}")
    return np.array(pos),np.array(normal),i

def eyes():
    wet,bsdf = material('Eyes | Malt beneath tear film',(.042,.016,.007),.199)
    bsdf.inputs['Coat Weight'].default_value = .34
    bsdf.inputs['Coat Roughness'].default_value = .098
    bsdf.inputs['Specular IOR Level'].default_value = .205
    node_color(wet,bsdf,'Iris')
    for side in [-1,1]:
        outward = np.array([0,side,0])
        def skull(u,w):
            return project(E+u*U+w*W+outward*.32,-outward)[0]
        def rim(f,g):
            return skull(f*.025,.0015*sin(f*2.625)+g*.0133*max(0,1-f*f)**.61)
        vertices,faces,colors = [],[],[]
        # A horizontally extended pupil, darker limbus, fine radial iris fibres.
        for i,f in enumerate(np.linspace(-.9999,.9999,113)):
            top,bottom = rim(f,1),rim(f,-1)
            for j,g in enumerate(np.linspace(-1,1,69)):
                p = bottom+(top-bottom)*(.5+.5*g)
                dome = (1-f*f)*(.0012+.0054*(1-g*g))
                p += outward*(dome+.00055)
                vertices.append(p)
                u,v = (p-E)@U, (p-E)@W
                a = np.arctan2(v,u)
                outer = np.hypot(u,v)/.0209
                pupil = ((abs(u+.001)/.0134)**2.8+(abs(v)/.0059)**2.8)**(1/2.8)
                detail = .74+.18*sin(a*93+outer*4)+.13*sin(a*157)+.1*sin(59*a+outer*6)
                sparkle = (.87-.38*g)*detail*(1-.72*abs(f)**4)
                iris = np.array([.045,.014,.005])*sparkle*smooth((1-outer)*4.1)
                iris *= smooth((pupil-1+.042*sin(a*26))*11)
                colors.append(iris+[.002,.0011,.00076])
                if i and j:
                    l = len(vertices)-1
                    faces.append((l-70,l-1,l,l-69)[::-side])
        surface_part("Horse | Wet eye",vertices,faces,wet,colors=colors)
        # Brush-like outer lashes, soft fine lower rim, isolated guard hairs.
        lashes,rad = [],[]
        for i in range(253):
            f = rng.uniform(-.958,.977)
            upper = i < 197
            g = 1 if upper else -1
            p = rim(f,g)
            L = rng.uniform(.009,.019) if upper else rng.uniform(.002,.006)
            if i%17 == 0:
                L *= 1.48
            k = np.linspace(0,1,6)[:,None]
            tangent = outward*(.85+.13*rng.random())+U*(.19+f*.38)+W*rng.normal(-.89 if upper else -.56,.16)
            lashes.append(p+L*(k*tangent+W*(.26*g*k*k))-outward*.00055)
            rad.append(np.linspace(rng.uniform(.000132,.000245),.000014,6))
        groom("Lashes | "+("Left" if side>0 else "Right"), np.array(lashes),np.array(rad),
              (.012,.006,.003),darkmat,bone="head")
eyes()

def scatter():
    # Sample triangles by area. Denser coverage on small facial planes.
    a,b,c = xyz[ids].transpose(1,0,2)
    area = .5*np.linalg.norm(np.cross(b-a,c-a),axis=1)
    head = (a[:,0]<-.965)&(a[:,2]>1.25)
    density = np.where(head, 635000., 154000.)
    density += (a[:,2]<.61)*58000.
    p = area*density*(.44 if DRAFT else .85)
    triangles = rng.choice(len(ids),int(p.sum()),p=p/p.sum())
    # Sorting by face keeps neighboring hairs local in the file and in Cycles.
    triangles.sort()
    B = rng.random((len(triangles),2),dtype=np.float32)
    B[B.sum(1)>1] = 1-B[B.sum(1)>1]
    # Keep anchors very slightly inside each UV triangle. The offset on the
    # hide is micrometres, but prevents float32 rounding across island seams.
    b = np.column_stack((B,1-B.sum(1)))
    b = .997*b+.001
    indices = ids[triangles]
    interpolate = lambda attr, ix: np.einsum('ij,ijk->ik',b,attr[ix])
    return (interpolate(xyz,indices),unit(interpolate(normals,indices)),
            interpolate(uvs,loops[triangles]),interpolate(pigment,indices))

def nap():
    P,N,tex,C = scatter()
    x,y,z = P.T
    t,h,u,w,n,e,mouth,ear = features(P)
    face = smooth((-x-.933)*12)
    cheek = face*smooth((abs(y)-.026)*19)
    ears = smooth((z-1.918)/.062)
    muzzle = face*smooth((.17-t)*12)
    legs = smooth((.948-z)*4.3)
    socks = smooth((.27-z)*8)
    scruff = ga((z-.189)/.061)*smooth((N[:,0]+.03)*2)
    # Leave bare rims at eyes, nostrils and lip. Keep short velvet on the nose.
    density = (1-face*smooth((1.37-n)/.38))*(1-face*smooth((1.58-e)/.39))
    density *= 1-.91*muzzle
    density *= smooth((z-.089)*68)
    keep = rng.random(len(P)) < density
    # Directional waves and flank whorls. Smoothly turn into the leg and jaw.
    patch = np.sin(x*124+z*59+3*np.sin(y*36))*np.cos(z*137+2*np.sin(x*85))
    flow = np.sin(32*x+23*z+1.6*np.sin(41*y))*np.cos(17*z+4*y)
    rot = np.arctan2(z-1.089,x-.315)+1.28
    whirl = ga((x-.315)/.136)*ga((z-1.089)/.19)
    shoulder = ga((x+.56-.43*(z-1.25))/.24)*ga((z-1.24)/.34)
    haunch = smooth((x-.38)*2.61)
    T = np.column_stack((.98-.62*shoulder-.42*haunch, np.sign(y)*.26,
                         -.51-.75*shoulder-.64*haunch+.21*flow))
    T = mix(T,np.column_stack((np.cos(rot),.12*flow,np.sin(rot))),whirl*1.47)
    T = mix(T,np.column_stack((.085+.21*flow,.08*patch,-np.ones_like(z))),legs)
    jaw = smooth((.006-h)*14)
    T = mix(T, -A[None,:]+jaw[:,None]*(A-.82*H+np.array([.3,0,-.6])),face)
    T = mix(T, np.column_stack((-.17+flow*.2,.12*np.sign(y),np.ones_like(z))),ears)
    # Curl around the eye and nasal opening.
    orb = ga((e-1.83)/1.2)*cheek
    T = mix(T, -U[None,:]+np.tanh(w*100)[:,None]*W[None,:]*np.tanh(u*100)[:,None],orb)
    T += (.104*patch+.102*flow)[:,None]*np.array([.2,.55,1])
    T += rng.normal(0,.118,T.shape)
    T = unit(T-(T*N).sum(1)[:,None]*N)
    lateral = np.cross(T,N)
    length = (.021+.005*flow+.0019*patch+.004*shoulder-.008*legs+.008*socks+.034*scruff)
    length *= (1-.59*face)*(1-.57*muzzle)*(1-.51*orb)
    length += ears*.001
    guard = rng.random(len(P)) < (.033+.104*scruff)
    length *= np.clip(rng.normal(1,.23,len(P)),.37,1.61)+.67*guard
    kink = rng.normal(0,.115,len(P))+.094*patch
    height = (.245+.078*flow+.059*patch+.157*ears+.21*guard)
    height += rng.normal(0,.058,len(P))
    height = np.clip(height,.097,.79)
    base = P-N*.00032
    elbow = P+length[:,None]*(T*.47+N*(height*.81)[:,None]+lateral*(.094*kink)[:,None])
    tip = P+length[:,None]*(T+N*height[:,None]+lateral*kink[:,None])
    radius = (.000161-.000062*face-.000034*guard)*rng.uniform(.69,1.26,len(P))
    if DRAFT:
        radius *= 1.34
    # Differentiate clusters as well as individual warm and dark hairs.
    tone = rng.lognormal(.035,.41,len(P))*(1+.16*patch+.185*flow)
    C = C*tone[:,None]*[.76,.68,.69]
    C = mix(C, [.612,.574,.465], smooth((C[:,2]-.079)*13)*.51)
    C = mix(C,[.02,.01,.006],.56*orb)
    C = mix(C,[.44,.252,.117],(.28+.55*rng.random(len(P)))*(rng.random(len(P))<.012))
    C = mix(C,[.011,.006,.004],smooth((z-1.984)/.083)*.59)
    C = mix(C,[.46,.286,.15],ears*ga((ear-.92)/.28)*smooth(-N[:,0])*.38)
    for label,selection in [('Coat | Face and ear velvet',face>.5),
                            ('Coat | Flanks and neck',(face<=.5)&(z>.76)),
                            ('Coat | Legs and fetlocks',z<=.76)]:
        use = selection & keep
        groom(label,np.stack((base[use],elbow[use],tip[use]),1),
              radius[use,None]*[1,.76,.071],C[use],coatmat,uv=tex[use])
nap()


def surface_uv(p,i):
    a,b,c = xyz[ids[i]]
    r,s = np.linalg.lstsq(np.column_stack((b-a,c-a)), p-a, rcond=None)[0]
    return np.array([1-r-s,r,s])@uvs[loops[i]]

def umber(n):
    base = np.array([.013,.0067,.0045])*rng.lognormal(.0,.76,(n,1))
    highlight = rng.random(n)
    return mix(base,[.151,.065,.021],(highlight>.957)*rng.uniform(.1,.48,n))

def brushed_guides(guides, roots, count, width, tuft, wind):
    """Cluster individual tapered fibres around a smooth centreline."""
    G = np.array(guides)
    n,k,_ = G.shape
    strand = np.repeat(G,count,axis=0)
    ns = len(strand)
    f = np.linspace(0,1,k)[None,:,None]
    # Every lock has a few strands that escape and several different lengths.
    loose = rng.random((ns,1,1)) < .097
    phase = rng.uniform(0,2*pi,(ns,1,3))
    frizz = rng.uniform(0,1,(ns,1,1))*.67+loose*1.62
    rate = rng.uniform(10,25,(ns,1,1))
    offset = rng.normal(0,tuft,(ns,1,3))
    variation = np.sin(phase+f*rate)*frizz*tuft*.52
    strand += offset*(.16+.75*np.sin(f*pi*.85)) + variation*np.sqrt(f)
    strand += (f**2.1)*rng.normal(0,wind,(ns,1,3))*(.67+loose*1.9)
    strand += rng.normal(0,tuft*.056,strand.shape)*f
    radii = width*rng.uniform(.57,1.27,(ns,1))*(1-.963*f[0,:,0]**2.8)
    stamps = np.repeat(roots,count,axis=0) if roots is not None else None
    tones = rng.lognormal(-.13,.64,(n,1))
    tones[rng.random(n) < .067] *= 3.45
    return strand,radii,umber(ns)*np.repeat(tones,count,axis=0),stamps

def soften(P):
    p = np.asarray(P)
    for _ in range(3):
        p[1:-1] = (p[2:]+2*p[1:-1]+p[:-2])*.25
    return p

def mane():
    guides, roots = [],[]
    for i in range(214):
        side = -1 if i%5 else 1
        x0 = rng.uniform(-1.024,-.341)
        root,normal,ix = project((x0,rng.uniform(-.015,.015),2.2),(0,0,-1))
        roots.append(surface_uv(root,ix))
        r = rng.uniform(.018,.059)
        phase = rng.uniform(0,pi*2)
        length = (.309+.041*sin(48*x0)+rng.normal(0,.05))*min(1,.57+(-x0-.34)*3)
        if side>0:
            length *= rng.uniform(.29,.71)
        drift = rng.uniform(.047,.177)
        # Turn the root over the crest before the lock falls along the neck.
        guide = [root-normal*.006,root+normal*r*.34,root+normal*r*.54+[0,side*.024,0]]
        for f in np.linspace(.015,1,22):
            x = x0+drift*f+.011*sin(phase+10*f)*f+.013*sin(14*f)
            z = root[2]-length*f
            hit,direction,_,_ = tree.ray_cast((x,side*.6,z),(0,-side,0))
            if hit is None:
                p = guide[-1]+np.array([.004,0,-.012])
            else:
                wave = .008*sin(phase+8*f)+.012*sin(13*f)
                p = np.array(hit)+np.array(direction)*(r*.77+wave+.015)
                p[1] += side*.012
            guide.append(p)
        guides.append(soften(guide))
    pts,radii,colors,uv = brushed_guides(guides,roots,43,.000143,.005,.011)
    # Resolve the tight fold over the crest, especially on backlit flyaways.
    def round_crest(p):
        v = np.concatenate((p[:,:1],p),axis=1)
        mid = (9*(v[:,1:7]+v[:,2:8])-v[:,:6]-v[:,3:9])/16
        return np.concatenate((np.stack((p[:,:6],mid),axis=2).reshape(len(p),12,-1),
                               p[:,6:]),axis=1)
    groom('Mane | Neck fall',round_crest(pts),round_crest(radii[:,:,None])[:,:,0],
          colors,darkmat,uv=uv)

def forelock():
    guides = []
    for i in range(86):
        y = rng.uniform(-.051,.054)
        length = rng.uniform(.162,.267)
        peak = rng.uniform(.013,.035)
        drift = rng.normal(.039,.013) if y>-.028 else rng.uniform(-.035,-.011)
        phase = rng.random()*pi*2
        guide = []
        for f in np.linspace(0,1,22):
            t = .629-f*length
            offset = y+drift*f+.011*sin(phase+6*f)*f+.01*sin(7*f)
            p,n,_ = project(O+t*A+np.array([0,offset,0])+H*.23,-H)
            lift = peak*(1-.56*f)+.006*sin(phase+10*f)
            guide.append(p+n*(lift*smooth(f*5)-.007*ga(f/.12)))
        guides.append(soften(guide))
    pts,radii,colors,_ = brushed_guides(guides,None,31,.000135,.004,.009)
    pts[:,:,2] -= .031*np.linspace(0,1,pts.shape[1])[None,:]**3
    groom('Mane | Forelock',pts,radii,colors,darkmat,bone='head')

def tail():
    guides = []
    for i in range(163):
        a = i*2.4
        b = rng.uniform(.06,1.)**.56
        length = rng.uniform(1.01,1.329)
        phase = rng.random()*pi*2
        guide = []
        for f in np.linspace(0,1,32):
            r = (.046+.043*f+.021*sin(3*pi*f))*b
            guide.append([.872+.24*(1-(1-f)**13)+.096*f+.048*sin(7*f)*f
                          +.019*sin(phase+13*f)*f+r*cos(a)*smooth(f*6),
                          r*sin(a)+.046*f*sin(5*f)+.019*sin(phase+11*f)*f,
                          1.434+.041*sin(7*f)*ga(f/.27)-length*f**1.29+r*cos(a)*(1-smooth(f*6))])
        guides.append(guide)
    pts,radii,colors,_ = brushed_guides(guides,None,64,.000182,.006,.010)
    groom('Tail | Switch',pts,radii,colors,darkmat,bone='tail')

def muzzle_hair():
    bristles,radii,colors = [],[],[]
    for s in [-1,1]:
        for i in range(490):
            t = rng.uniform(-.034,.119)
            h = rng.uniform(-.055,.019)
            p,n,_ = project(O+t*A+H*h+np.array([0,s*.32,0]),(0,-s,0))
            length = rng.uniform(.015,.053) if i<97 else rng.uniform(.003,.011)
            f = np.linspace(0,1,6)[:,None]
            drift = n*rng.uniform(.7,1)-A*rng.uniform(.15,.63)+H*rng.uniform(-.34,.34)
            bristles.append(p-.0004*n+length*(drift*f+np.array([.03,.02*s,-.28])*f*f))
            radii.append(np.linspace(rng.uniform(.000066,.000158),.000009,6))
            colors.append([.236,.143,.07] if i%6==0 else [.031,.017,.009])
    groom('Whiskers | Lip and chin',np.asarray(bristles),np.asarray(radii),
          np.asarray(colors),darkmat,bone='head')

def hoof_finish():
    horn,p = material('Foot | Scuffed horn',(.043,.032,.026),.58)
    noise = detail(horn,77,.57,.0019,(1,1,.068))
    ramp = new_node(horn,'ValToRGB',-369,126)
    ramp.color_ramp.elements[0].position = .27
    ramp.color_ramp.elements[0].color = (.019,.015,.013,1)
    ramp.color_ramp.elements[1].position = .76
    ramp.color_ramp.elements[1].color = (.122,.087,.055,1)
    horn.node_tree.links.new(noise.outputs[0],ramp.inputs[0])
    horn.node_tree.links.new(ramp.outputs[0],p.inputs[0])
    for obj in group.objects:
        if obj.name.startswith('Horse | Hoof'):
            obj.data.materials[0] = horn
        elif obj.name.startswith('Horse | Coronet'):
            obj.data.materials[0] = horn
            for v in obj.data.vertices:
                v.co.z += rng.uniform(-.002,.002)
    for rear in (True,False):
        for s in (-1,1):
            cx,cy = (.74 if rear else -.59),s*(.17 if rear else .155)
            strands,rad = [],[]
            for i in range(1320):
                a = rng.random()*pi*2
                z = rng.uniform(.115,.165)
                d = np.array([cos(a),sin(a),0])
                p,n,_ = project(np.array([cx-.019,cy,z])+d*.131,-d)
                length = rng.uniform(.037,.08)+max(0,d[0])*.038
                f = np.linspace(0,1,8)[:,None]
                end = d*.02+[rng.normal(-.025,.004),rng.normal(0,.005),-length]
                strands.append(p-.0016*n+f*end+n*.009*np.sin(pi*f))
                rad.append(np.linspace(.0002,.000016,8))
            bone = ('hind' if rear else 'fore')+'3.'+('L' if s>0 else 'R')
            color = [.58,.494,.391] if rear and s<0 else umber(len(strands))
            groom('Feet | '+bone,np.array(strands),np.array(rad),color,coatmat,bone=bone)

mane()
forelock()
tail()
muzzle_hair()
hoof_finish()

def aim(obj,pos,focus):
    obj.location = pos
    obj.rotation_euler = (Vector(focus)-obj.location).to_track_quat('-Z','Y').to_euler()

def light(name, pos, color, power, length, width, focus):
    data = bpy.data.lights.new(name,'AREA')
    data.shape = 'RECTANGLE'
    data.size = length
    data.size_y = width
    data.color = color
    data.energy = power
    obj = bpy.data.objects.new(name,data)
    studio.objects.link(obj)
    aim(obj,pos,focus)

def camera(name, pos, target, scale):
    data = bpy.data.cameras.new(name)
    obj = bpy.data.objects.new(name,data)
    studio.objects.link(obj)
    data.type = 'ORTHO'
    data.ortho_scale = scale
    aim(obj,pos,target)
    return obj

for obj in list(studio.objects):
    if obj.type in {'LIGHT','CAMERA'}:
        bpy.data.objects.remove(obj,do_unlink=True)
scene.world.color = (.09,.115,.143)
slate = bpy.data.materials['Slate']
slate.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.043,.054,.058,1)
light('Tall window',(-3.3,-3.1,4.1),(1,.833,.679),510,2.4,1.35,(-.42,0,1.29))
light('Blue hour',(1.36,2.12,3.47),(.72,.854,1),670,3.7,.83,(-.2,0,1.46))
light('Side bounce',(2.92,-3.7,2.17),(.752,.878,1),252,3,2.22,(-.1,0,1))
light('Switch rim',(2.59,.34,1.73),(.84,.887,1),62,.41,1.38,(1.15,0,.94))
light('Edge',(-2.73,1.15,2.47),(1,.718,.464),177,1.44,.45,(-1.1,0,1.67))
light('Eye catch',(-3.4,-2.3,2.13),(1,.922,.85),52,.75,1.37,(-1.15,0,1.65))
whole = camera('01 | Winter bay',(-3.7,-9,2.34),(-.115,0,1.039),3.43)
portrait = camera('02 | Portrait',(-5.36,-6,2.78),(-1.124,0,1.714),1.23)
macro = camera('03 | Eye',(-3.8,-5.6,2.18),(-1.215,-.108,1.742),.316)
muzzle = camera('04 | Muzzle',(-5.7,-4.7,2.03),(-1.418,-.03,1.445),.37)
reverse = camera('05 | Off side',(1.6,7,2.34),(-.096,0,1.035),3.58)
scene.render.engine = 'CYCLES'
scene.cycles.samples = 7 if DRAFT else 28
scene.cycles.max_bounces = 3
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 3
scene.cycles.transmission_bounces = 3
scene.cycles.sample_clamp_indirect = 3.5
scene.cycles.adaptive_threshold = .02
scene.cycles.use_denoising = True
scene.cycles.use_preview_denoising = True
# Retain fine fibre detail in the darks that otherwise vanishes in denoising.
bpy.context.view_layer.cycles.denoising_store_passes = True
comp = bpy.data.node_groups.new('Winter | Strand detail','CompositorNodeTree')
scene.compositing_node_group = comp
comp.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
layers = comp.nodes.new('CompositorNodeRLayers')
layers.location = (-330,0)
blend = comp.nodes.new('ShaderNodeMix')
blend.data_type = 'RGBA'
blend.inputs[0].default_value = .15 if DRAFT else .205
dst = comp.nodes.new('NodeGroupOutput')
dst.location = (240,0)
comp.links.new(layers.outputs['Image'],blend.inputs[6])
# Clamp outlying white samples against the local denoised colour. Keep dark
# detail at the edges of each hair without introducing bright speckles.
peak = comp.nodes.new('ShaderNodeVectorMath')
peak.operation = 'SCALE'
peak.inputs['Scale'].default_value = 1.63
peak.location = (-299,-375)
clamp = comp.nodes.new('ShaderNodeVectorMath')
clamp.operation = 'MINIMUM'
clamp.location = (-86,-348)
comp.links.new(layers.outputs['Image'],peak.inputs[0])
comp.links.new(layers.outputs['Noisy Image'],clamp.inputs[0])
comp.links.new(peak.outputs[0],clamp.inputs[1])
comp.links.new(clamp.outputs[0],blend.inputs[7])
comp.links.new(blend.outputs[2],dst.inputs[0])
scene.cycles.filter_width = 1.0
scene.cycles_curves.shape = 'RIBBONS'
scene.cycles_curves.subdivisions = 0
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.view_settings.exposure = -.18
scene.render.image_settings.color_mode = 'RGB'
scene.render.resolution_percentage = 100
scene.render.resolution_x,scene.render.resolution_y = 2400,1760
scene.camera = whole
scene.render.filepath = '//'+STEM+'.png'
scene.render.film_transparent = False
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active = body
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        space = area.spaces.active
        space.region_3d.view_perspective = 'CAMERA'
        space.overlay.show_overlays = False
        space.shading.color_type = 'MATERIAL'
        space.shading.light = 'STUDIO'
        space.region_3d.view_camera_zoom = 12
if '--no-save' not in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT / (STEM+'.blend')),compress=True)
if '--gpu' in sys.argv:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'
    prefs.get_devices()
    if any(d.type=='OPTIX' for d in prefs.devices):
        for device in prefs.devices:
            device.use = device.type=='OPTIX'
        scene.cycles.device = 'GPU'
scene.render.use_persistent_data = True
for cam,flag,suffix,w,h in [(macro,'--eye','-Eye',1920,1280),(portrait,'--head','-Head',2160,1800),
                            (whole,'--body','',2400,1760),(muzzle,'--lips','-Muzzle',1680,1200),
                            (reverse,'--rear','-Rear',1600,1120)]:
    if flag in sys.argv or ('--render' in sys.argv and cam in (portrait,macro,whole)):
        scene.camera = cam
        scene.render.resolution_x,scene.render.resolution_y = w,h
        scene.render.resolution_percentage = 49 if DRAFT else 100
        scene.render.filepath = str(OUTPUT / (STEM+suffix+'.png'))
        bpy.ops.render.render(write_still=True)
