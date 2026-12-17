"""Bell Hollows dripstone, bedding and collapse debris, in metres.

Build with Workshop.py -- --vale ValeSpeleothem. The origin is in the rock
at the floor or ceiling and +X faces the open passage. Every cluster is a
single closed skin for the same triangle collision as Greywater's cliffs.
"""
from math import cos, exp, hypot, pi, sin, sqrt, tau
from random import Random

import bmesh
import bpy
from mathutils.bvhtree import BVHTree
from mathutils.noise import noise, noise_vector, seed_set

from Keep import Carving
from ValeCrags import dress, shell


STONE = "48_108_103_96"


def boss(m, x, y, centre, rx, ry, h):
    # The broad spread of a drip pool joins all of its lobes below datum.
    rings = []
    for u in (-1., -.74, -.35, 0., .46, .76, .91, .99):
        r = sqrt(1.-u*u*.98)
        rings.append([(x+rx*r*cos(a), y+ry*r*sin(a), centre+h*u)
                      for a in (tau*i/24 for i in range(24))])
    m.loft(rings, STONE)


def flute(m, rng, x, y, start, tip, r, hanging=False, thin=False):
    """Rounded flowstone shoulders, splashed steps and a wandering drip axis."""
    rand = rng.uniform
    phase, shift = rand(0., tau), rand(0., tau)
    ribs = rng.randint(4, 9)
    nr = 14 if thin else 34
    levels = 19 if thin else 58
    tilt_x, tilt_y = rand(-.27,.27)*r, rand(-.28,.28)*r
    neck = rand(.4,.92)
    # Older growth left irregular terraced shoulders, running nearly
    # horizontally but cutting across different vertical flutes.
    ages = [(rand(.14,.89), rand(.03,.12), rand(.08,.22)) for _ in range(6)]
    rings = []
    for i in range(levels+1):
        t = .5-.5*cos(pi*i/levels)
        z = start+(tip-start)*t
        if hanging:
            # A broad skirt of wet flowstone bridging onto a narrow tube.
            radius = .048+.52*(1.-t)**neck+.65*(1.-t)**3
            radius *= 1.+.11*sin(13.*t+shift)+.05*cos(29.*t+phase)
        else:
            # Growth around a splash point rolls into an irregular dome.
            radius = (neck+.52*(1.-t)**2)*(1.-.45*t)*sqrt(1.-.998*t**26)
            radius *= 1.+.12*cos(9.*t+phase)+.085*sin(13.*t+shift)
        cx = x+tilt_x*t+.053*r*sin(8.*t+phase)
        cy = y+tilt_y*t+.065*r*cos(6.*t+shift)
        ring = []
        for j in range(nr):
            a = tau*j/nr
            u = t+.016*cos(a*3+shift)+.014*sin(a*2+5*t)
            band = sum(strength*exp(-((u-stage)/span)**2) for stage,span,strength in ages)
            vein = .5+.5*sin(a*ribs+phase+.42*sin(t*8.+a*3))
            ribs_r = (.91+.26*vein**2+.08*cos(a*3.+shift)+.061*sin(2.*a-4.*t)
                      if hanging and thin else
                      .89+.44*vein**2+.08*cos(a*3.+shift)+.085*sin(2.*a-4.*t))
            radius_xy = r*radius*ribs_r*(1.+band+.028*sin(88.*u+shift))
            ring.append((cx+cos(a)*radius_xy,cy+sin(a)*radius_xy,z))
        rings.append(ring)
    m.loft(rings, STONE)


def colony(rng, small):
    """A colony forms in a line under a common crack, then merges at its foot."""
    m = Carving()
    rand = rng.uniform
    boss(m,0,0,-.14,.89,1.46,.34)
    if small:
        columns = [(-.13,-.16,.36,1.12),(-.26,-.62,.23,.77),(.42,-.32,.18,.82),
                   (.19,.55,.31,1.62),(-.26,.73,.21,1.26),(.5,.14,.13,.57),
                   (.34,-.86,.19,.51),(-.5,-.41,.18,.58)]
    else:
        columns = [(-.08,-.38,.55,3.84),(-.26,.01,.32,3.08),(.29,-.56,.32,2.71),
                   (.41,-.08,.19,1.93),(-.17,.65,.38,2.39),(.19,.82,.27,1.57),
                   (.05,-1.02,.23,1.96),(-.45,.82,.22,1.23),(.36,.35,.17,1.34)]
    for x,y,r,h in columns:
        flute(m,rng,x,y,-.18,h,r)
        # Subsidiary runs weld to the main column as their fans spread.
        for j in range(6):
            a = j*2.4+rand(-.4,.4)
            d = r*rand(.61,1.14)
            flute(m,rng,x+cos(a)*d,y+sin(a)*d,-.13,h*rand(.24,.82),
                  r*rand(.30,.51),thin=True)
    for _ in range(91):
        a = rand(0.,tau)
        d = rand(.68,1.03)
        x,y = .81*d*cos(a),1.39*d*sin(a)
        radius = rand(.035,.12)
        boss(m,x,y,-.04,radius,radius*rand(.81,1.61),radius*rand(1.2,2.65))
    return m


def pendants(rng):
    """Successive generations of stalactites along two intersecting joints."""
    m = Carving()
    rand = rng.uniform
    boss(m,0,0,-.13,1.05,1.27,.44)
    for x,y,h,r in [(-.21,.15,2.62,.48),(.39,.39,1.91,.24),(-.08,-.46,1.66,.31),
                    (.31,.88,1.14,.2),(-.15,-.85,1.15,.22),(.44,-.35,2.24,.27),
                    (-.49,-.45,1.35,.19),(-.58,.18,.92,.29),(-.41,.68,1.28,.24)]:
        flute(m,rng,x,y,-.18,h,r,True)
        for i in range(6):
            a = 2.4*i+rand(-.37,.37)
            u,v = cos(a)*r,sin(a)*r
            flute(m,rng,x+u*.76,y+v*.76,-.16,h*rand(.33,.93),r*rand(.18,.44),True,True)
    for _ in range(52):
        a,d = rand(0.,tau),rand(.62,.91)
        flute(m,rng,d*cos(a),1.24*d*sin(a),-.17,rand(.26,1.21),rand(.043,.138),True,True)
    return m


def curtain(rng):
    """Calcite curtains solidify along folded seams on a slanting roof."""
    m = Carving()
    rand = rng.uniform
    boss(m,0,0,-.14,.92,1.94,.47)
    for layer,(offset,drop,bend) in enumerate(((-.39,1.89,.4),(.02,3.21,2.1),(.41,1.23,1.))):
        def seam(i,t):
            u = i/176.
            y = (u-.5)*(3.48-.33*abs(layer-1))
            # The lower edge follows descending flutes. Faster drips
            # leave a succession of longer, finely serrated scallops.
            wave = y*14.+bend+.91*sin(7.*y+2.)+.61*sin(2.*y)
            length = drop*(.63-.19*y+.22*cos(3.7*y+bend)+.13*sin(wave))
            length += .17*cos(27.*y+3.*bend)+.065*sin(41.*y)
            length = max(.24,length*(.17+.83*sin(u*pi)**.31))
            x = offset+.18*cos(wave+t*.29)+.10*cos(4.5*y+bend)+.043*sin(wave*2.+.7)
            y += .025*sin(wave+2.5*t)+.08*t*sin(2.*y)
            return x,y,-.24+t*(length+.24)
        rings = []
        for i in range(13):
            t = i/12
            row = [seam(j,t) for j in range(177)]
            edge = .028+.112*(1.-t)**2
            rings.append([(x+edge,y,z) for x,y,z in row]+
                         [(x-edge,y,z) for x,y,z in reversed(row)])
        m.loft(rings,STONE)
        for j in range(4,174,rng.randint(3,6)):
            x,y,low = seam(j,1.)
            flute(m,rng,x,y,-.15,low*rand(.75,1.17),rand(.048,.143),True,True)
    return m


def slab(m,rng,x,y,base,depth,width,h,spin,rake):
    """Truncated joint faces split across the dipping bedding plane."""
    rand = rng.uniform
    # Corner losses differ by joint but persist from the root to the break.
    outline = [(-1.,-.56),(-.68,-1.),(.42,-1.),(.93,-.79),(1.,-.08),
               (.92,.67),(.58,.99),(-.48,1.),(-1.,.71)]
    outline = [(u*depth*rand(.80,1.12),v*width*rand(.82,1.16)) for u,v in outline]
    rings = []
    for t,r in ((0.,.8),(.18,1.),(.69,.99),(.91,.96),(.98,.88),(1.,.65)):
        ring = []
        for u,v in outline:
            side = r+rand(-.034,.034)
            a = x+side*(cos(spin)*u-sin(spin)*v)-.14*h*t
            b = y+side*(sin(spin)*u+cos(spin)*v)
            ring.append((a,b,base+h*(t+rand(-.021,.021))-rake*(a-x)-.154*(b-y)))
        rings.append(ring)
    m.loft(rings,STONE)


def collapse(rng,low):
    m = Carving()
    rand = rng.uniform
    # A fallen roof breaks into overlapping plates on a bed of scree.
    slab(m,rng,0.,0.,-.44,.99,1.8,.57,.052,.17)
    if low:
        for x,y,h,r,a in ((-.33,-.34,.86,.56,.25),(-.14,.54,.64,.66,-.36),
                          (.53,-.55,.45,.51,-.51),(-.48,1.,.39,.43,.34),
                          (-.32,-1.03,.67,.45,-.34),(.47,.89,.29,.4,.14)):
            slab(m,rng,x,y,-.22,r,r*1.22,h+.22,a,rand(-.37,.51))
    else:
        for j in range(5):
            x,y = rand(-.55,-.23),-.96+.5*j
            t = -.31
            h = (1.57,2.34,2.46,2.02,1.27)[j]
            while t<h:
                span = min(rand(.24,.68),h-t)
                slab(m,rng,x+rand(-.13,.29),y,t-.08,rand(.52,.82),rand(.32,.75),
                     span+.16,rand(-.16,.13),rand(-.06,.24))
                t += span
            slab(m,rng,.39,y+rand(-.11,.09),-.28,rand(.26,.53),rand(.41,.73),
                 rand(.51,1.62),rand(-.51,.46),rand(-.06,.5))
    for _ in range(32):
        y = rand(-1.22,1.22)
        r = rand(.12,.34)
        slab(m,rng,rand(-.67,.77) if low else rand(.31,.89),y,-.21,r,r*1.5,
             rand(.31,.67),rand(-.61,.63),rand(.0,.54))
    return m


def weather(mesh, stone):
    # Displace while the skin is still dense. All faces share one field so
    # ripples follow the contact lines without seams between growth centres.
    for vert in mesh.vertices:
        x,y,z = vert.co
        u,v,w = noise_vector((x*2.3,y*2.1,z*1.35))
        grain = noise((x*19.,y*19.,z*15.))
        if stone:
            s = z+.192*y+.14*x+.047*u
            rake = y-.31*z+.24*x+.047*w
            joint = x+.21*y+.19*z+.041*v
            def cleft(d, spacing, width):
                depth = min(abs(d-k) for k in spacing)
                return max(0.,1.-depth/width)
            beds = cleft(s, (.04,.25,.55,.71,1.27,1.61,1.93,2.15,2.45),.071)
            along = cleft(rake, (-1.56,-1.17,-.62,.14,.38,1.19,1.65),.074)
            across = cleft(joint, (-.82,-.12,.24,.85),.069)
            grain = .022*grain+.053*noise((x*7.,y*6.,s*12.))
            lip = .095*abs(noise((x*1.8,y*3.1,s*6.)))
            vert.co = (x+.092*u+grain+lip-(beds*.21+.18*along)*max(-.41,min(1.,x*3.)),
                       y+.092*v+grain+.17*across-.123*beds,
                       z+.057*w+.34*grain-.17*across-.122*along)
        else:
            rib = noise((x*15.,y*15.,z*1.6))
            lip = .009*sin(76.*z+3.*w)+.017*grain+.018*rib
            vert.co = x+.043*u+lip,y+.04*v+.76*lip,z+.033*w+.024*grain


def inspect(mesh):
    # Collapse of opposing faces in sub-centimetre slots can introduce
    # self-intersections. Collapse an edge only when the two adjacent
    # triangles share no other neighbours, preserving a closed surface.
    bm = bmesh.new()
    bm.from_mesh(mesh)
    def near(v):
        return {e.other_vert(v) for e in v.link_edges}
    for step in range(32):
        bm.faces.ensure_lookup_table()
        bm.faces.index_update()
        tree = BVHTree.FromBMesh(bm)
        hits = {v for i,j in tree.overlap(tree) if i<j
                for v in (*bm.faces[i].verts,*bm.faces[j].verts)}
        if not hits:
            break
        if step%4==3:
            bm.edges.index_update()
            edges = {e for v in hits for e in v.link_edges}
            busy = set()
            for e in sorted(edges,key=lambda edge: (edge.calc_length(),edge.index)):
                if not e.is_valid or busy.intersection(e.verts):
                    continue
                a,b = e.verts
                if len(near(a)&near(b))!=2:
                    continue
                busy.update(near(a)|near(b))
                bmesh.ops.pointmerge(bm,verts=[a,b],merge_co=(a.co+b.co)*.5)
        else:
            bmesh.ops.smooth_vert(bm, verts=list(hits), factor=.55, use_axis_x=True,
                                  use_axis_y=True, use_axis_z=True)
    else:
        raise ValueError("Intersecting surfaces in "+mesh.name)
    assert all(e.is_manifold for e in bm.edges)
    assert bm.calc_volume(signed=True)>0
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def mineral(obj, size, stone):
    mesh = obj.data
    lo = [min(v.co[j] for v in mesh.vertices) for j in range(3)]
    hi = [max(v.co[j] for v in mesh.vertices) for j in range(3)]
    dx,dy,height = size
    for v in mesh.vertices:
        x,y,z = v.co
        v.co = (dx*((x-lo[0])/(hi[0]-lo[0])-.5),dy*((y-lo[1])/(hi[1]-lo[1])-.5),
                height*z/hi[2] if z>=0 else .38*z/-lo[2])
    mesh.update()
    palette = {}
    mesh.materials.clear()
    for f in mesh.polygons:
        x,y,z = f.center
        seam = noise((x*2.,y*1.7,z*.74))
        run = noise((x*6.,y*6.,z*.89))
        if stone:
            pigment = round(99.+8.*seam+5.*run+7.*noise((x,y,z*7.)))
            rgb = (pigment+4,pigment,pigment-4)
        else:
            # Iron stains the older deposits. Fresh tips carry paler lime.
            age = min(1.,max(0.,z/height))
            pigment = round(128.+17.*age+15.*seam+9.*run+8.*noise((x,y,z*3.)))
            rgb = (pigment+13,pigment,pigment-17)
        key = "48_%d_%d_%d" % rgb
        if key not in palette:
            palette[key] = len(palette)
            mesh.materials.append(bpy.data.materials.get(key) or bpy.data.materials.new(key))
        f.material_index = palette[key]
        f.use_smooth = True


def build():
    kit = {}
    for suffix, seed, sculpt, size, voxel, count in (
        ("Curtain", 4601, curtain, (1.6,3.6,3.4), .019, 24500),
        ("Pendants", 7567, pendants, (2.,2.5,2.6), .015, 21000),
        ("Organ", 4931, lambda r: colony(r,False), (2.,3.,3.8), .017, 22500),
        ("Candles", 6359, lambda r: colony(r,True), (1.6,2.1,1.65), .015, 15100),
        ("Bed", 349, lambda r: collapse(r,False), (2.4,4.,2.6), .018, 17400),
        ("Talus", 1267, lambda r: collapse(r,True), (2.1,3.4,1.), .016, 11100),
    ):
        name = "ValeCrag"+suffix
        print("Sculpting",name,flush=True)
        seed_set(seed)
        stone = suffix in ("Bed","Talus")
        obj = sculpt(Random(seed)).finish(name)
        shell(obj,voxel)
        weather(obj.data,stone)
        # The shared remesh pass closes eroded seams, removes enclosed
        # fragments and decimates by curvature before Workshop bakes AO.
        dress(obj,count,voxel,keep=True)
        inspect(obj.data)
        mineral(obj,size,stone)
        if suffix in ("Curtain","Pendants"):
            # Half turn around X keeps outward winding on the hanging sets.
            for vert in obj.data.vertices:
                vert.co.y *= -1.
                vert.co.z *= -1.
            obj.data.update()
        inspect(obj.data)
        kit[name] = [obj]
    return kit
