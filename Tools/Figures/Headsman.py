"""The headsman of Greywater. Rebuildable Blender concept in metres, facing -Y."""
from math import sin, cos, pi, exp, tau
from random import Random
import bpy
from mathutils import Vector as V, Matrix
import numpy as np
import anatomy
import HeadsmanAnatomy
import HeadsmanSkin
import HeadsmanBody
import HeadsmanHood
import HeadsmanVisage
import HeadsmanFinish as finish_detail


def build():
    rng = Random(6137)
    coll = bpy.data.collections.new("Greywater | Executioner")
    bpy.context.scene.collection.children.link(coll)
    root = bpy.data.objects.new("Executioner | The Headsman", None)
    coll.objects.link(root)
    root.empty_display_size = .1

    def finish(name, color, rough=.65, metal=0., grain=320, bump=.00065, scale=14):
        m = bpy.data.materials.new("Headsman | " + name)
        m.diffuse_color = (*color, 1)
        m.use_nodes = True
        nodes, link = m.node_tree.nodes, m.node_tree.links.new
        shader = nodes.get("Principled BSDF")
        shader.inputs["Metallic"].default_value = metal
        if name=="Sooted wool":
            shader.inputs["Specular IOR Level"].default_value = .22
        shader.inputs["Roughness"].default_value = rough
        coord = nodes.new("ShaderNodeTexCoord")
        coord.location = (-980, 120)
        def noise(freq, y):
            n = nodes.new("ShaderNodeTexNoise")
            n.location = (-740, y)
            n.inputs["Scale"].default_value = freq
            n.inputs["Detail"].default_value = 5
            n.inputs["Roughness"].default_value = .68
            link(coord.outputs["Object"], n.inputs['Vector'])
            return n.outputs[0]
        ramp = nodes.new('ShaderNodeValToRGB')
        ramp.location = (-470,320)
        a, b = ramp.color_ramp.elements
        a.position, b.position = .27, .74
        a.color = (*[i*.21 for i in color], 1.)
        b.color = (*[i*1.62 for i in color], 1.)
        link(noise(scale, 320), ramp.inputs[0])

        n = nodes.new('ShaderNodeBump')
        n.location = (-375,-80)
        n.inputs["Distance"].default_value = bump
        n.inputs["Strength"].default_value = .76
        # Mid-frequency creases plus fine grain at true metre scale.
        fine = noise(grain, -390)
        crease = noise(grain*.25, -50)
        h = nodes.new("ShaderNodeMixRGB")
        h.location = (-535,-50)
        h.inputs[0].default_value=.64
        link(crease,h.inputs[1])
        link(fine,h.inputs[2])
        dirt = nodes.new("ShaderNodeMixRGB")
        dirt.location = (-165,365)
        dirt.blend_type = "MULTIPLY"
        dirt.inputs[0].default_value = .69
        fleck = nodes.new('ShaderNodeValToRGB')
        fleck.location = (-490,710)
        fleck.color_ramp.elements[0].position = .35
        fleck.color_ramp.elements[1].position = .66
        link(crease, fleck.inputs[0])
        link(ramp.outputs[0],dirt.inputs[1])
        link(fleck.outputs[0],dirt.inputs[2])
        link(dirt.outputs[0],shader.inputs["Base Color"])
        link(h.outputs[0],n.inputs["Height"])
        r = nodes.new("ShaderNodeMapRange")
        r.location = (-325,-385)
        r.inputs[3].default_value = max(.08,rough-.22)
        r.inputs[4].default_value = min(.99,rough+.22)
        link(crease,r.inputs[0])
        link(r.outputs[0],shader.inputs["Roughness"])
        link(n.outputs[0], shader.inputs["Normal"])
        return m

    wool = HeadsmanHood.hessian('Sackcloth | binding', .87)
    fold = HeadsmanHood.hessian('Sackcloth | cowl', .68)
    hide = finish("Heavy tanned apron", (.074,.035,.019), .56,grain=187,bump=.0017,scale=8)
    worn = finish("Frayed edges", (.133,.06,.022), .60)
    glove = finish("Blackened glove", (.03,.019,.012), .559,grain=304,bump=.00114)
    boot = finish("Oiled oxhide", (.031,.018,.013), .528, grain=229,bump=.00132)
    muddy = finish("Scuffed boots",(.051,.031,.019),.735,.03,grain=98,bump=.0031,scale=25)
    trouser = finish("Sooted wool", (.035,.033,.03), .9,grain=450)
    iron = finish("Hammered iron", (.26,.228,.18), .38,.84, grain=105)
    cord = finish("Waxed thread", (.227,.127,.059))
    dark = finish("Tarnish", (.105,.085,.07), .44, .78,grain=153)

    finish_detail.cloth_weave(trouser)
    mask = finish_detail._stains()
    apron = finish_detail.bloodied(hide,mask)
    patch_hide = finish_detail.bloodied(boot,mask)

    def attach(name, data, mat):
        o = bpy.data.objects.new("HM | "+name, data)
        coll.objects.link(o)
        o.parent = root
        data.materials.append(mat)
        return o

    def mesh(name, pts, faces, mat, sub=1, thick=0):
        data = bpy.data.meshes.new("HM | "+name)
        data.from_pydata(pts, [], faces)
        data.update()
        for p in data.polygons:
            p.use_smooth = True
        o = attach(name, data, mat)
        if sub:
            mod = o.modifiers.new("Smooth contours", "SUBSURF")
            mod.levels = mod.render_levels = sub
        if thick:
            mod = o.modifiers.new("Folded edges", "SOLIDIFY")
            mod.thickness = thick
            mod.offset = -1
        return o

    def line(name, paths, mat, radius, loop=False):
        data = bpy.data.curves.new("HM | "+name,'CURVE')
        data.dimensions = "3D"
        data.bevel_depth = radius
        data.bevel_resolution = 1
        data.use_fill_caps = True
        for path in paths:
            spl = data.splines.new('POLY')
            spl.points.add(len(path)-1)
            for p, v in zip(spl.points,path):
                p.co = (*v, 1.)
            spl.use_cyclic_u = loop
        return attach(name, data, mat)

    def surface(name, fn, mat, n=48, steps=30, loop=True, sub=1, thick=0, cut=None, cap=False):
        pts = [fn(i/(n if loop else n-1), j/steps) for j in range(steps+1) for i in range(n)]
        fs = []
        for j in range(steps):
            for i in range(n if loop else n-1):
                if cut and cut((i+.5)/n, (j+.5)/steps):
                    continue
                a, b = n*j+i, n*j+(i+1)%n
                fs.append((a,b,b+n,a+n))
        if cap:
            fs.extend((tuple(reversed(range(n))), tuple(range(n*steps,n*steps+n))))
        return mesh(name,pts,fs,mat,sub,thick)

    def oval(name,c,r,mat,n=12):
        def fn(u,t):
            a,b = tau*u, (pi-.07)*(t-.5)
            return (c[0]+r[0]*sin(a)*cos(b),c[1]-r[1]*cos(a)*cos(b),c[2]+r[2]*sin(b))
        return surface(name,fn,mat,n,8,sub=0,cap=True)

    def profile(rows):
        def sample(z):
            for row, nxt in zip(rows, rows[1:]):
                if z <= nxt[0]: break
            t = min(1.,max(0.,(z-row[0])/(nxt[0]-row[0])))
            return tuple(a+(b-a)*t for a,b in zip(row[1:],nxt[1:]))
        return sample

    def ring(name,rows,mat,warp=None,n=48,sub=1,thick=0,cap=False):
        def fn(u,t):
            a = tau*u
            row = rows[round(t*(len(rows)-1))]
            z,x,y,w,d = row
            if warp:
                x,y,z,w,d = warp(a,x,y,z,w,d)
            return (x+w*sin(a), y-d*cos(a), z)
        return surface(name,fn,mat,n,len(rows)-1,sub=sub,thick=thick,cap=cap)

    def belt(name,x,y,z,w,d,h,mat,tilt=0,thick=.006):
        rows = [(z+h*u,x,y,w+v,d+v) for u,v in [(-.5,0),(-.44,.002),(.44,.002),(.5,0)]]
        def warp(a,x,y,z,w,d):
            return x,y,z+tilt*sin(a),w,d
        ring(name,rows,mat,warp,thick=thick)
        if h>.038:
            line(name+" | welt", [[(x+(w+.002)*sin(a),y-(d+.002)*cos(a),z+tilt*sin(a)+s*h*.397) for a in np.arange(0,tau,.08)] for s in [-1,1]],worn,.00125,True)

    # Tapered trunk and the powerful trapezius, continuous beneath the harness.
    trunk = [(.85,.19,.138,.01),(1.02,.203,.159,.0),(1.14,.196,.153,.0),
             (1.24,.217,.157,0),(1.37,.252,.174,-.005),(1.437,.262,.184,-.012),
             (1.495,.274,.173,-.009),(1.54,.268,.138,.005),(1.582,.207,.098,-.006),
             (1.625,.115,.083,-.042),(1.655,.078,.067,-.042),
             (1.678,.058,.057,-.041),(1.73,.043,.042,-.043)]
    sample = profile(trunk)
    def chest(a,z,pad=0):
        w,d,y = sample(z)
        p = .020*exp(-((z-1.43)/.08)**2)*max(0,cos(a))*(1-exp(-(sin(a)/.15)**2))
        return ((w+pad)*sin(a), y-(d+pad+p)*cos(a),z)
    body, groups = anatomy.form(True)
    HeadsmanAnatomy.build(coll,root,body,groups,HeadsmanSkin.skin())
    quads = np.array(groups['body'])
    for s, hand in ((-1,'r'),(1,'l')):
        shift = .025*s
        # Pose original hand topology in a relaxed curl.
        wrist = body[np.unique(groups['joint-'+hand+'-hand'])].mean(0)
        axis = V((s*.38,-.82,-.48)).normalized()
        D = V((-.055*s,-.248,-1)).normalized()
        R = Matrix.Rotation(.98*s,3,D) @ axis.rotation_difference(D).to_matrix()
        p = (body-wrist)@np.array(R).T
        mask = (p@np.array(D)>-.043)&(s*body[:,0]>.34)
        f = quads[mask[quads].all(1)]
        idx,inv = np.unique(f,return_inverse=True)
        points=p[idx]*1.26
        # Curl in local hand space. Rotate the finger cross sections with the
        # arc, so that flexing the joints never pinches the fingertips flat.
        extent = np.maximum(-points[:,2]-.104,0.)
        bend = .073 if s<0 else .085
        angle = extent/bend
        points[:,0]*=1-np.clip(.16*(-points[:,2]-.07)/.099,0,.16)
        offset=points[:,1]+.031-.148*extent
        points[:,1]+=(bend-.007-offset)*(1-np.cos(angle))
        points[:,2]+=extent-(bend-offset)*np.sin(angle)
        points[:,0]+=s*.009*np.clip((-s*points[:,0]-.055)/.022,0,1)
        points[:,0]*=1.16
        points[:,1]*=1.34
        # Leather gussets trace the underlying back of the hand.
        from mathutils.bvhtree import BVHTree
        glove_faces=inv.reshape(f.shape).tolist()
        tree=BVHTree.FromPolygons(points.tolist(),glove_faces)
        transform=np.array(Matrix.Rotation(-s*.78,3,D))
        translation=np.array([s*.412,-.124+shift,.891])
        mesh("Gloves | "+hand,(points@transform.T+translation).tolist(),
             glove_faces,glove,sub=1,thick=.0024)
        ridges, needle = [],[]
        for j,(x0,x1) in enumerate(((-.019,-.039),(-.003,-.003),(.015,.028),(.031,.056))):
            ridge=[]
            for t in np.linspace(0,1,30):
                x=s*(x0+(x1-x0)*t)
                z=-.023-t*(.095-.004*j)-.001*sin(19*t)
                pos=tree.ray_cast((x,-.16,z),(0,1,0))[0]
                if pos is not None:
                    pos.y-=.0008
                    ridge.append(V(np.array(pos)@transform.T+translation))
            if len(ridge)>4:
                ridges.append(ridge)
                needle.extend([[ridge[i],ridge[i+1]] for i in range(1,len(ridge)-1,3)])
        line("Gloves | piping",ridges,hide,.00162)
        line("Gloves | raised stitching",needle,worn,.0018)
        # Short fitted gauntlets expose the tendons above the wrist.
        shoulder,elbow,anchor=HeadsmanAnatomy.joints(s)
        def cuff(a,z,pad=0):
            p=anchor+(elbow-anchor)*(z-anchor[2])/(elbow[2]-anchor[2])
            t=(z-anchor[2]+.041)/.155
            w=.043+.007*cos(pi*t)+.022*t*t
            d=.047+.006*cos(pi*t)+.022*t*t
            pleat=sin(138*z+2.7*sin(2*a)+.63*sin(a*5+z*14))
            puff=pad+.0016*cos(11*a-51*z)+.0021*pleat+.0011*cos(243*z+4*sin(2*a))
            return (s*p[0]+(w+puff)*sin(a),p[1]-(d+puff)*cos(a),z+.003*sin(a-1)+.008*cos(a))
        base=anchor[2]-.041
        surface("Bracers | "+hand,lambda u,t:cuff(tau*u,base+.155*t),boot,72,38,thick=.0045)
        for z in (base,base+.155):
            line("Bracers | rolled hem", [[cuff(a,z,.001) for a in np.arange(0,tau,.07)]],hide,.0024,True)
        for sign in (-1,1):
            p=lambda z:cuff(s*.54+sign*.214,z,.00075)
            line("Bracers | seam",[[p(z) for z in np.linspace(base+.021,base+.134,29)]],worn,.001)
            for i in range(6):
                z=base+.039+i*.015
                oval("Bracer lacing eyelet",p(z),(.0034,)*3,dark)
                if i<5:
                    line("Bracers | bound",[[cuff(s*.54+sign*.214*(1.-2*t),z+.015*t,.0028)
                          for t in np.linspace(0,1,10)]],hide,.0019)
        for z in (base+.018,base+.136):
            surface("Bracer strap",lambda u,t:cuff(u*tau,z+.023*(t-.5),.0055),hide,80,5,thick=.005)
            for u in (-1,1):
                line("Bracers | welt",[[cuff(a,z+.009*u,.00575) for a in np.arange(0,tau,.068)]],worn,.00088,True)
            for a in [-.60,0,.69]:
                oval("Strap pin",cuff(a*s,z,.006),(.0045,)*3,iron)
        # Greaved boots and gathered wool over the knee.
        x = s*.181
        y = -.047*s
        def bootwarp(a,x,y,z,w,d):
            k = .006*cos(43*z+4*a)+.004*sin(74*z+2*a)
            return x,y,z+.01*sin(a*2+14*z),w+k,d+k
        ring("Breeches",[(z,s*cx,y+cy,w,d) for z,cx,cy,w,d in [
            (.33,.181,0,.068,.068),(.43,.18,0,.078,.075),(.45,.18,.0,.093,.09),
            (.475,.178,0,.084,.089),(.512,.169,-.024,.105,.113),(.564,.16,-.021,.1,.112),
            (.578,.159,-.027,.088,.103),(.61,.156,-.014,.109,.115),(.71,.142,0,.115,.126),
            (.85,.112,.016,.123,.134),(.97,.095,.017,.109,.133),(1.06,.088,.01,.107,.119)]],trouser,bootwarp,cap=True)
        # Folded shafts, separate turned soles, welt and a stitched vamp.
        shaft_at = profile([(.084,.077,.088),(.133,.076,.086),(.17,.071,.070),
                    (.204,.086,.08),(.221,.078,.074),(.26,.082,.083),(.304,.095,.093),
                    (.367,.103,.102),(.411,.106,.103),(.457,.101,.098)])
        def shaft(a,z,pad=0):
            width,depth=shaft_at(z)
            fold=.0034*sin(104*z+3.2*sin(2*a+7*z))+.00165*sin(216*z+2*cos(a*4+z*5))
            k=pad+fold*exp(-((z-.253)/.121)**2)+.0018*sin(6*a+z*21)
            return x+(width+k)*sin(a),y-(depth+k)*cos(a),z+.007*sin(2*a+z*14)
        surface("Boot shafts",lambda u,t:shaft(tau*u,.084+.373*t),boot,62,60,thick=.009)
        for a in (-1.16,1.16):
            line("Quarter seam",[[shaft(a,z,.001) for z in np.linspace(.158,.45,52)]],muddy,.003)
            line("Boot | stitched quarter",[[shaft(a-.058,z,.002),shaft(a-.058,z+.006,.002)]
                 for z in np.arange(.161,.447,.011)],worn,.001)
        for z,w,d,h in [(.417,.116,.114,.057),(.239,.096,.097,.038),(.163,.087,.092,.034)]:
            belt("Boot strap",x,y,z,w,d,h,hide,.014*s)
            def fastening(a,b,lift=.004):
                return (x+(w+lift)*sin(a*s),y-(d+lift)*cos(a*s),z+.014*sin(a)+h*b)
            for a in (-.31,.01,1.17):
                oval("Boot hobnail",fastening(a,0,.002),(.0051,)*3,iron)
            line("Boot | hammered loop",[[fastening(a,b) for a,b in [
                 (.4,-.53),(.44,-.62),(.868,-.62),(.91,-.52),(.91,.52),(.868,.62),(.44,.62),(.4,.53)]]],
                 dark,.0036,True)
            line("Boot | tongue",[[fastening(.38,0),fastening(.73,0,.011)]],iron,.0029)

        shoe_at=profile([(.0,.086,.168,-.087),(.003,.093,.175,-.087),(.022,.094,.175,-.087),
                  (.03,.092,.174,-.087),(.037,.093,.173,-.087),(.042,.088,.168,-.087),
                  (.062,.087,.166,-.087),(.078,.085,.163,-.086),(.09,.083,.154,-.079),
                  (.101,.082,.132,-.061),(.119,.081,.112,-.041),(.132,.077,.096,-.025),
                  (.164,.074,.077,-.006),(.206,.068,.07,0.)])
        def shoe(a,z,pad=0):
            w,d,cy=shoe_at(z)
            k=pad+.0023*sin(186*z+2.7*cos(a*3))*exp(-((z-.119)/.032)**2)
            # Broad, slightly squared toe. Compress around the arch, not the heel.
            width=1+(.16*cos(a)-.09*sin(2*a*s)-.105*cos(2*a))*max(0,1-z/.186)
            u=(w+k)*width*sin(a)
            v=cy-(d+k)*cos(a)
            bend=.145*s
            return (x+u*cos(bend)-v*sin(bend), y+v*cos(bend)+u*sin(bend),z)
        surface("Soles",lambda u,t:shoe(u*tau,.039*t),glove,62,13,cap=True)
        surface("Vamp",lambda u,t:shoe(u*tau,.034+.171*t),muddy,62,43,cap=True)
        for z,r,mat in ((.015,.0017,boot),(.031,.0035,hide),(.0365,.0026,muddy)):
            line("Boot | welt",[[shoe(a,z) for a in np.arange(0,tau,.06)]],mat,r,True)
        line("Boot | stitches",[[shoe(a,.033,.0026),shoe(a+.049,.033,.0026)]
              for a in np.arange(0,tau,.093)],worn,.0012)
        def toe(a,pad=.0013):
            return shoe(a,.115-.048*abs(a)**1.6,pad)
        line("Boot | toe seam",[[toe(a) for a in np.linspace(-1.35,1.35,57)]],hide,.0035)
        line("Boot | toe stitches",[[toe(a,.0048),toe(a+.053,.0048)]
              for a in np.arange(-1.33,1.33,.09)],worn,.00124)


    # Pleats fall unevenly from the waist. Wrapped panel overlaps the back.
    def skirt(u,t):
        a = -2.01+u*4.16
        z = .456+.043*sin(a*2.8)+.041*sin(6*a+.6)+.01*cos(22*a)+.005*sin(47*a)+.09*u
        k = .011*sin(9*a+2*t)+.008*sin(14*a-3*t)+.004*cos(26*a+7*t)
        w = .307-.088*t*t*t+k*(1-.5*t)
        d = .26-.086*t*t*t+k*(1-.5*t)
        return (w*sin(a),-.024*(1-t)-d*cos(a)-.033*sin(a)*cos(a)*(1-t),z+(1.12-z)*t)
    surface("Apron | split skirt",skirt,apron,100,38,loop=False,thick=.008)
    def back(u,t):
        a = tau*u
        w = .271-.064*t*t
        d = .193-.032*t*t
        k = .009*cos(12*a+3*t)+.006*cos(23*a-2*t)
        z = .694+.04*sin(a*3)+.023*cos(a*7)
        return ((w+k)*sin(a),.013-(d+k)*cos(a),z+(1.063-z)*t)
    surface("Apron | underskirt",back,trouser,88,23,thick=.008)

    def bind(name,fn,mat,rad=.003,steps=95):
        line(name, [[fn(i/steps) for i in range(steps+1)]],mat,rad)
    def stitch(name,fn,mat=cord,rad=.0009,steps=46):
        line(name, [[fn((i+t)/steps) for t in (0,.62)] for i in range(steps)],mat,rad)
    bind("Apron | hem",lambda u:skirt(u,0),worn)
    stitch("Apron | hemming",lambda u:skirt(u,.025),steps=85)
    for u in (0,1):
        bind("Apron | edging",lambda t:skirt(u,t),worn)
        stitch("Apron | edging",lambda t:skirt(abs(u-.009),t))
    # A repaired vertical tear and stretched hand stitching.
    def raised(u,t):
        a = -2.01+4.16*u
        return V(skirt(u,t))+V((.0018*sin(a),-.0018*cos(a),0))
    bind("Apron | old cut",lambda v:raised(.359+.004*sin(8*v),.075+v*.203),boot,.0026)
    for i in range(7):
        u=.359+.004*sin(8*i/7)
        t=.09+.028*i
        line("Apron | repairs",[[raised(u+(j-.5)*.016,t+.012*j)
               for j in np.linspace(0,1,8)]],cord,.00155)
    for u in (.299,.788):
        bind("Apron | vertical seam",lambda t:raised(u,t),boot,.0023)
        stitch("Apron | waxed thread",lambda t:raised(u+.005,t))
    # Curved patch panel set into the hide.
    def patch(u,t):
        p = V(skirt(.577+u*.125+.009*t, .218+.17*t-.016*u))
        return p+V((.003,-.0045,0))
    surface("Leather patch",patch,patch_hide,18,14,loop=False,thick=.003)
    # The outside of a mended patch holds a polished seam. Bring the
    # thread slightly proud of the bevel and angle alternate saddle stitches.
    def proud(u,t):
        return patch(u,t)+V((.00155,-.00182,0))
    for s in (.057,.943):
        bind("Patch | edging",lambda x:proud(x,s),hide,.00143,26)
        bind("Patch | edging",lambda x:proud(s,x),hide,.00143,22)
        for flip,steps in ((False,14),(True,9)):
            paths=[]
            for i in range(steps):
                q=[]
                for v in (0.,.5,1.):
                    u=(i+.08+.66*v)/steps
                    t=s+(.021 if i%2 else -.021)*(v-.5)
                    q.append(proud(t,u) if flip else proud(u,t))
                    q[-1]+=V((.00131,-.00138,0))*sin(v*pi)
                paths.append(q)
            line("Patch | saddle stitch",paths,cord,.00123)

    def bib(u,t):
        a = (u*2-1)*(1.8-1.2*t+.09*sin(6*t))
        z = 1.048+t*(.392+.026*(u*2-1)**2)
        return chest(a,z,.012+.004*sin(8*a+11*t)+.0025*sin(22*a+7*t))
    surface("Apron | bib",bib,apron,72,40,loop=False,thick=.008)
    bind("Rolled bib",lambda u:bib(u,1),worn,.004)
    stitch("Bust seam",lambda u:bib(u,.976),steps=27)
    for s in (0,1):
        bind("Underarm piping",lambda t:bib(s,t),boot,.004)
        stitch("Underarm seam",lambda t:bib(abs(s-.017),t),steps=34)

    for s in (-1,1):
        # Smooth continuous strap from bib over trapezius and down the back.
        path = [(0,.109,-.226,1.38),(.12,.117,-.219,1.43),
                (.23,.133,-.184,1.487),(.34,.155,-.112,1.543),
                (.43,.16,-.067,1.589),(.5,.157,-.012,1.61),
                (.57,.149,.06,1.588),(.67,.134,.137,1.526),
                (.77,.119,.18,1.424),(.89,.109,.16,1.255),(1,.093,.147,1.098)]
        strap_at = profile(path)
        def strap(u,t):
            x,y,z = strap_at(t)
            if z<1.535:
                side=x*s+(u-.5)*.059
                vertex = chest(np.arcsin(side/(sample(z)[0]+.019)),z,.022 if z<1.46 else .014)
                if t<.37:
                    y=vertex[1]
                else:
                    y=sample(z)[2]+(sample(z)[1]+.009)*(1-(side/(sample(z)[0]+.015))**2)**.5
            return (x*s+(u-.5)*.059,y,z-.016*(u-.5)*s)
        surface("Harness | braces",strap,boot,8,25,loop=False,sub=2,thick=.009)
        for u in (.07,.93):
            bind("Harness | raised seams",lambda t: strap(u,t),worn,.00195)
            stitch("Harness | stitches",lambda t: strap(.048+u*.904,t),steps=56)
        for t in ((.027,.079,.205,.255) if s<0 else (.027,.079)):
            x,y,z = strap(.5,t)
            oval("Shoulder rivets",(x,y-.001,z),(.009,.006,.009),iron)
        def buckle(name,x,y,z,w,h):
            line(name, [[(x+a*w,y,z+b*h) for a,b in [
                 (-1,-.7),(-.89,-1),(.89,-1),(1,-.7),(1,.7),(.89,1),(-.89,1),(-1,.7)]]],iron,.005,True)
            if name!="Girdle clasp":
                line(name+" pin",[[(x-w,y,z),(x+w*.5,y-.009,z)]],iron,.0038)
        if s<0:
            buckle("Brass slide",.121*s,-.219,1.437,.036,.026)
    # Short rear tension strap between the two braces.
    def rear(u,t):
        return chest(pi+(u-.5)*1.31,1.309+(t-.5)*.048+.011*(u-.5),.018)
    surface("Harness | bridge",rear,boot,40,8,loop=False,thick=.009)
    for t in (.102,.898):
        bind("Rear strap piping",lambda u:rear(u,t),hide,.0018)
    for u in (.066,.135,.865,.934):
        oval("Rear rivet",rear(u,.5),(.007,)*3,iron)
    belt("Covered waist",0,0,1.073,.224,.192,.113,trouser,.01,thick=.065)
    belt("Broad girdle",0,0,1.089,.236,.204,.113,boot,.017)
    belt("Cinching strap",0,0,1.085,.242,.214,.066,hide,.014)
    buckle("Girdle clasp",-.017,-.226,1.085,.06,.043)
    # The tongue lies on a thinner band pulled through the buckle.
    def tongue(a,h,raise_by=0.):
        return ((.249+raise_by)*sin(a),-(.218+raise_by)*cos(a),1.085+.014*sin(a)+h)
    for s in (-1,1):
        stitch("Girdle | saddle stitch",lambda u:tongue(-1.34+2.78*u,s*.024,-.0035),rad=.00089,steps=74)
    for a in (-.111,.042,.183):
        oval("Girdle | punch",tongue(a,0,.002),(.0054,.0036,.0053),glove)
    line("Girdle | bent pin",[[V((-.069,-.226,1.085)),V((-.024,-.236,1.0848)),
                              V((.006,-.233,1.085)),V(tongue(.042,0,.002))]],dark,.00465)
    for a in np.arange(.32,5.94,.165):
        x,y,z =  .245*sin(a),-.216*cos(a),1.085+.014*sin(a)
        oval("Belt studs",(x,y,z),(.008,.008,.008),iron if a>.78 else dark)
    for a in (-1.34,-.68,.772,1.44):
        x,y,z = .245*sin(a),-.214*cos(a),1.086+.014*sin(a)
        surface("Belt keeper",lambda u,t:(.253*sin(a+.124*(u-.5)),-.221*cos(a+.124*(u-.5)),z+(t-.5)*.118),boot,8,8,loop=False,thick=.009)
        for t in (-1,1):
            oval("Keeper pin",(x*1.034,y*1.036,z+t*.043),(.006,)*3,iron)

    # Shoulder cape cut to irregular points beneath the corded neck.
    def cape(u,t):
        a = u*tau
        edge = (1.537+.024*abs(sin(a))**4-.132*abs(cos(a+.154))**7
                +.008*cos(6*a)+.008*sin(a*13)+.003*cos(a*35)+.002*sin(73*a))
        z = edge + t*(1.66-edge)
        wrinkle = (.011*sin(10*a+1.6*t)+.007*cos(17*a-2*t)+.003*sin(29*a+.2*t)
                   +.003*sin(22*t+7*a+cos(8*a)))*(1-.73*t)
        w = .237*(1-t)**1.18+.114*t+wrinkle+.016*sin(pi*t)
        d = (.235-.015*cos(a))*(1-t)**1.07+.117*t+wrinkle+.016*sin(pi*t)
        x,y = w*sin(a),-.037-.025*t-d*cos(a)
        # Lift the low folds over the shoulder blades. A soft maximum
        # preserves the fluting where the cloth is already clear of the back.
        if cos(a)<-.42 and t<.85:
            half,depth,center = sample(z)
            back = center+depth*max(0.,1.-(x/half)**2)**.5
            lift = back+.014-y
            fade = min(1.,(-cos(a)-.42)/.35,(.85-t)/.35)
            y += fade*fade*(3-2*fade)*.5*(lift+(lift*lift+.00005)**.5)
        return (x,y,z)
    surface("Cowl | lappets",cape,fold,218,36,thick=.007)
    def rim(u,t):
        a=tau*u
        return V(cape(u,t))+V((.0023*sin(a),-.0023*cos(a),.001))
    bind("Cape binding",lambda u:rim(u,0),wool,.003,220)
    stitch("Cape stitches",lambda u:rim(u,.064),worn,.00116,steps=122)
    skull, eyes = HeadsmanVisage.build(coll, root)
    HeadsmanHood.build(coll, root, skull, eyes)
    belt("Neck binding",0,-.061,1.653,.13,.132,.026,fold,.009)
    # A diagonal, load-bearing sash tucks under the belt at the waist.
    def sash(u,t):
        a = -1.18 + t*1.93
        z = 1.116+.393*t+.064*(u-.5)
        return chest(a,z,.025+.007*t+.002*cos(a*7))
    surface("Harness | diagonal",lambda u,t:sash(1-u,t),boot,12,70,loop=False,thick=.01)
    for u in (.065,.935):
        bind("Sash edging",lambda t:sash(u,t),worn,.0023)
        stitch("Waxed seam",lambda t:V(sash(.068+.864*u,t))+V((0,-.001,0)),cord,.00102,48)
    for t in (.145,.19,.71,.751,.878,.93):
        for u in (.245,.755):
            oval("Harness rivet",sash(u,t),(.006,)*3,iron)
    # Stitched keeper over the cross strap.
    def keeper(u,t):
        p = V(sash(1-u,.568+t*.064))
        return p+V((-.001,-.005-.003*sin(pi*t),0))
    surface("Harness | keeper",keeper,hide,8,6,loop=False,thick=.005)
    for t in (.135,.865):
        bind("Keeper binding",lambda u:keeper(u,t),worn,.00145)
    for u in (.167,.833):
        oval("Keeper stud",keeper(u,.5),(.0047,)*3,iron)
    # An iron ring and weathered chain at the right hip.
    def link_at(name,x,y,z,w,h,r,angle=0):
        line(name,[[(x+w*cos(angle)*sin(t),y+w*sin(angle)*sin(t),z+h*cos(t)) for t in np.arange(0,tau,.19)]],iron,r,True)
    link_at("Suspension ring",-.174,-.169,1.032,.041,.045,.006,-.51)
    for i in range(16):
        t=i/15
        link_at("Girdle chain",-.168-.108*t,-.184+.215*t**2,1.008-.145*sin(pi*t)+.018*t,
                .012,.021,.0035, -.6+.5*pi*(i%2)-t*.62)
    # A knotted, two-ply cord at the nape.
    def rope_path(t):
        a = t*tau
        return V((.14*sin(a),-.059-.148*cos(a),1.653+.008*sin(a)+.002*cos(4*a)))
    for i in range(2):
        bind("Cowl | cord",lambda t: rope_path(t)+.0032*V((sin(t*tau)*cos(t*tau*36+i*pi),
             -cos(t*tau)*cos(t*tau*36+i*pi),sin(t*tau*36+i*pi))),cord,.0035,446)
    knot=rope_path(.91)
    for i in range(4):
        bind("Cowl | knot",lambda t:knot+V((.012*sin(t*tau)-.003*i,-.013*cos(t*tau),.013*sin(2*t*tau+i))),cord,.0036,36)
    for i in range(2):
        def tail(t):
            return knot+V((-.013*t+.011*sin(t*3+i*3)*t,-.010*t-.009*sin(t*5),-(.111+i*.048)*t))
        bind("Cowl | tassel",tail,cord,.004)
        for j in range(5):
            bind("Frayed ends",lambda t:tail(1)+V((.005*sin(j)*t,.005*cos(j)*t,-.014*t)),cord,.001,5)
    # Break up the tidy cowl edge with a few splintered warp threads.
    for fn, count in ((cape,43),(skirt,31)):
        fragments=[]
        for _ in range(count):
            u=rng.random()
            p=V(fn(u,0))
            length=rng.uniform(.004,.016)
            fragments.append([p, p+V((.001,.001,-length*.42)),p+V((rng.uniform(-.003,.003),0,-length))])
        line("Snagged warp",fragments,fold if fn==cape else hide,.00085)
    HeadsmanBody.refine(coll, root)
    HeadsmanAnatomy.fit(coll)
    HeadsmanAnatomy.settle(coll)
    return coll, root
