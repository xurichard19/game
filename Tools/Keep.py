"""Original Blackthorn gatehouse stonework and fittings.

Run through the project Blender exporter. Dimensions are metres. The facade
faces +X and the artist origin is on the supporting surface. Material names
encode the stone or metal family and tint for Unreal's world-space shader.
"""
from math import atan2, cos, pi, sin, sqrt, tau

import bpy
import bmesh
from mathutils import Vector as V


ASH = "1_145_139_126"
CAP = "1_172_162_144"
SHADE = "1_103_98_93"
HOLLOW = "1_53_51_51"
IRON = "1_53_49_47"
BRASS = "1_183_134_71"
COPPER = "1_87_107_98"
MARBLE = "1_125_119_107"
SLATE = "2_56_62_68"


def circle(n):
    return [tau * i / n for i in range(n)]


def pointed(r, h, s):
    """One of the two tangent circular arcs of a pointed arch."""
    R = (r*r + h*h) / (2*r)
    a = s*atan2(h, R-r)
    return (r+R*(cos(a)-1), R*sin(a))


class Carving:
    def __init__(self):
        self.p = []
        self.faces = []
        self.materials = []
        self.paint = []

    def face(self, corners, material):
        self.faces.append(tuple(corners))
        if material not in self.materials:
            self.materials.append(material)
        self.paint.append(self.materials.index(material))

    def loft(self, rings, material, closed=False):
        """Skin a profile swept along a curve or around a centreline."""
        first = len(self.p)
        n = len(rings[0])
        for ring in rings:
            self.p.extend(ring)
        count = len(rings)
        for i in range(count if closed else count-1):
            a = first+i*n
            b = first+((i+1) % count)*n
            for j in range(n):
                t = (j+1) % n
                self.face([a+j,a+t,b+t,b+j], material)
        if not closed:
            self.face(reversed(range(first,first+n)), material)
            self.face(range(first+(count-1)*n,first+count*n), material)

    def turn(self, x, y, z, profile, material=ASH, n=12, flute=0):
        # Profile pairs are (height, radius). Paired ridges give a fluted shaft.
        rings = []
        for h, r in profile:
            rings.append([(x+cos(a)*r*(1-flute*(i%2)), y+sin(a)*r*(1-flute*(i%2)), z+h)
                          for i, a in enumerate(circle(n))])
        self.loft(rings,material)

    def tablet(self, x, y, z, w, d, h, material=ASH, bevel=.018):
        a,b=w*.5,d*.5
        c=min(bevel,a*.39,b*.38,h*.34)
        rings=[]
        for drop,inset in ((0,c),(c,0),(h-c,0),(h,c)):
            r,t=a-inset,b-inset
            rings.append([(x+p,y+q,z+drop) for p,q in
                          ((r-c,t),(-r+c,t),(-r,t-c),(-r,c-t),(-r+c,-t),
                           (r-c,-t),(r,c-t),(r,t-c))])
        self.loft(rings, material)

    def tube(self, path, radius, material=CAP, sides=6, closed=False, axis=(1,0,0)):
        pts=[V(p) for p in path]
        rings=[]
        for i, p in enumerate(pts):
            before=pts[i-1] if i or closed else p
            after=pts[(i+1)%len(pts)] if i+1<len(pts) or closed else p
            tangent=(after-before).normalized()
            r=radius if isinstance(radius, (float,int)) else radius[i]
            a=tangent.cross(V(axis)).normalized()
            b=tangent.cross(a)
            rings.append([tuple(p+(cos(t)*a+sin(t)*b)*r) for t in circle(sides)])
        self.loft(rings,material,closed)

    def rosette(self, x, y, z, radius, lobes=4, material=CAP, size=.1, resolution=24):
        points=[]
        for a in circle(resolution):
            r=radius*(1 if not lobes else .81+.19*cos(a*lobes))
            points.append((x,y+r*cos(a),z+r*sin(a)))
        self.tube(points, radius*size, material, 5, True)

    def bow(self, x, y, z, r, h, width, material=CAP, n=12, sides=6):
        for side in (-1,1):
            path=[]
            for i in range(n+1):
                w, rise=pointed(r,h,i/n)
                path.append((x,y+side*w,z+rise))
            self.tube(path,width,material,sides)

    def finish(self,name):
        data=bpy.data.meshes.new(name)
        data.from_pydata(self.p,[],self.faces)
        data.validate(verbose=False)
        for mat in self.materials:
            data.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat))
        if len(self.paint) != len(data.polygons):
            raise RuntimeError(f"Invalid face in {name}")
        data.polygons.foreach_set("material_index",self.paint)
        bm=bmesh.new()
        bm.from_mesh(data)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method="BEAUTY")
        bm.to_mesh(data)
        bm.free()
        data.update()
        obj=bpy.data.objects.new(name,data)
        bpy.context.scene.collection.objects.link(obj)
        return obj


def portal(m):
    # The existing doorway springs at 3.42 m. Hook the innermost moulding
    # onto each voussoir and project the outer one beyond the impost.
    for i in range(5):
        m.bow(.355+i*.191,0,3.42,2.187+.244*i,3.307+.278*i,.076,
              CAP if i % 2 == 0 else MARBLE,24,8)
        m.bow(.336+i*.191,0,3.42,2.091+.244*i,3.219+.278*i,.034,SHADE,24,5)
    m.bow(1.312,0,3.42,3.426,4.875,.094,CAP,26,8)
    m.bow(1.235,0,3.42,3.522,5.001,.051,SHADE,26,6)

    # A band of individually cut dog-tooth bosses laid out radially.
    for side in (-1,1):
        for i in range(26):
            a=(i+.5)/26
            y,z=pointed(3.418,4.856,a)
            b,h=pointed(3.418,4.856,a-.003)
            theta=atan2(z-h,y-b)
            rings=[]
            for x,w in ((1.36,.094),(1.42,.10),(1.52,.025)):
                rings.append([(x, side*(y+w*cos(t+theta)),3.42+z+w*sin(t+theta))
                              for t in circle(4)])
            m.loft(rings,CAP if i%3 else ASH)
        for i in range(8):
            t=(i+.48)/9
            y,z=pointed(3.48,4.93,t)
            # Scrolled crockets on the outside of the drip mould.
            path=[(1.25,side*(y+.36*sin(u)),3.42+z+.303*(1-cos(u)))
                  for u in [j*.31 for j in range(8)]]
            m.tube(path,[.103,.1,.087,.065,.081,.097,.112,.074],ASH,7)

        for k in range(4):
            y=side*(2.212+.352*k)
            x=1.238
            m.turn(x,y,0,[(0,.206),(.17,.206),(.25,.19),(.28,.162),(.33,.173),
                          (.38,.165),(.44,.131),(2.985,.127),(3.021,.163),(3.097,.16),
                          (3.114,.127),(3.22,.188),(3.26,.211),(3.32,.207)],
                   ASH if k%2 else MARBLE,14)
            for j in range(5):
                u=pi*(j-2)*.223
                px=x+.126*cos(u)
                py=y+.126*sin(u)
                m.turn(px,py,.416,[(0,.033),(.12,.025),(2.54,.026),(2.62,.039)],CAP,6)
            for z in (.48,1.622,2.903):
                m.turn(x,y,z,[(0,.149),(.029,.164),(.067,.151)],CAP,10)
        for z in (.11,3.302):
            m.tablet(1.215,side*2.922,z,.62,1.947,.155,CAP)
        # A small ornamental diamond in each spandrel.
        m.rosette(.211,side*2.907,7.547,.486,4,ASH,.154)
        m.rosette(.225,side*2.907,7.547,.562,0,CAP,.073)
        m.rosette(.218,side*2.907,7.547,.191,4,CAP,.29)

    # Deep relief tympanum with a pierced sun above the divided oak doors.
    # A curved screen is trimmed to fit within the spring of the arch.
    for i in range(9):
        w0,h0=pointed(2.078,3.19,.25+i*.75/9)
        w1,h1=pointed(2.078,3.19,.25+(i+1)*.75/9)
        w1=max(.002,w1)
        m.loft([[(x,s*w,z) for x,s in ((.077,-1),(.077,1),(.265,1),(.265,-1))]
                for w,z in ((w0,3.42+h0),(w1,3.42+h1))],SHADE)
    _,low=pointed(2.078,3.19,.25)
    m.tablet(.259,0,3.42+low-.072,.31,3.97,.142,CAP)
    m.rosette(.318,0,5.364,.811,0,CAP,.062,60)
    m.rosette(.326,0,5.364,.709,8,CAP,.055,64)
    m.rosette(.339,0,5.364,.278,0,BRASS,.154,24)
    m.rosette(.333,0,5.364,.209,4,BRASS,.119,20)
    for a in circle(8):
        m.tube([(.326,r*cos(a),5.364+r*sin(a)) for r in (.211,.656)],
               [.046,.019],BRASS,6)
    for side in (-1,1):
        m.rosette(.294,side*1.121,4.979,.304,3,CAP,.128)
        m.rosette(.289,side*1.121,4.979,.371,0,ASH,.098)
    m.turn(1.28,0,8.16,[(0,.205),(.18,.238),(.24,.189),(.285,.215),
                         (.326,.173),(.77,.078),(.849,.123),(.932,.044)],CAP,12)


def canopy(m):
    # A recessed niche under a canopied hood at either side of the doors.
    m.tablet(.01,0,1.454,.116,.879,2.514,HOLLOW)
    m.tablet(.073,0,1.36,.377,1.148,.111,CAP)
    for side in (-1,1):
        y=side*.491
        m.turn(.056,y,.15,[(0,.139),(.17,.168),(.21,.151),(.31,.127),(.42,.092),
                           (3.43,.094),(3.55,.152),(3.68,.159),(3.77,.122),
                           (8.49,.097),(8.61,.158),(8.83,.161),(9.45,.025)],ASH,8)
    m.bow(.104,0,3.46,.382,.519,.059,CAP,9)
    m.bow(.076,0,3.46,.506,.655,.062,SHADE,9)
    # Heraldic escutcheon with a raised rim and a central lozenge.
    contour=[(-.382,.394),(0,.302),(.382,.394),(.359,-.12),(.271,-.324),
             (0,-.59),(-.271,-.324),(-.359,-.12)]
    m.loft([[(x,y*s,2.54+z*s) for y,z in contour] for x,s in ((.06,.89),(.149,1),(.18,.911))],COPPER)
    m.tube([(.162,y*.96,2.54+z*.96) for y,z in contour],.029,BRASS,6,True)
    m.tube([(.184,0,2.791),(.184,.216,2.492),(.184,0,2.156),(.184,-.216,2.492)],
           .032,BRASS,6,True)
    m.rosette(.192,0,2.479,.128,4,BRASS,.198,24)
    for z in (4.27,4.627,8.27):
        m.tablet(.056,0,z,.455,1.263,.168,CAP)
    m.turn(.063,0,4.728,[(0,.478),(.19,.39),(.233,.423),(.29,.39),(.398,.278),
                         (.46,.306),(.657,.215),(2.61,.037),(2.669,.081),(2.789,.027)],ASH,12)
    for i in range(5):
        theta=(i-2)*tau/10
        x0,y0=cos(theta),sin(theta)
        m.turn(.062+.331*x0,.331*y0,4.784,[(0,.096),(.62,.083),(.7,.101),
                                          (.78,.094),(1.482,.013)],CAP,6)
    m.rosette(.084,0,7.876,.306,4,CAP,.155,24)
    m.rosette(.087,0,7.876,.377,0,ASH,.116,24)


def arch_frame(m):
    # Nominal 1.32 m wide, 5.4 m tall. Columns form continuous drip returns.
    for side in (-1,1):
        m.turn(.219,side*.776,.016,
               [(0,.118),(.098,.118),(.144,.091),(.212,.111),(.262,.072),
                (4.04,.072),(4.11,.092),(4.16,.087),(4.221,.113),(4.295,.111)],
               ASH,10)
        m.turn(.161,side*.647,.016,[(0,.051),(4.351,.051)],SHADE,7)
        m.tablet(.209,side*.776,4.295,.218,.264,.124,CAP)
        m.bow(.204,side*.307,4.066,.304,.418,.047,ASH,8,5)
    m.bow(.226,0,4.389,.815,1.216,.086,CAP,14)
    m.bow(.203,0,4.389,.638,.972,.033,SHADE,14)
    m.rosette(.171,0,4.881,.187,3,CAP,.162,18)
    m.tablet(.183,0,-.166,.483,1.802,.109,ASH)
    for y in (-.681,.681):
        m.turn(.157,y,-.425,[(0,.046),(.052,.076),(.172,.156),(.206,.148)],ASH,8)


def string_course(m):
    # Pearls and quatrefoils between two lengths of cut stone. One metre bay.
    m.tablet(.012,0,-.249,.124,1.,.498,SHADE)
    for sign in (-1,1):
        m.tablet(.042,0,.231*sign-.04,.139,1.,.08,CAP)
        m.tube([(.095,-.5,.174*sign),(.095,.5,.174*sign)],.026,ASH)
        m.rosette(.087,.251*sign,0,.181,4,CAP,.177)
        m.rosette(.088,.251*sign,0,.073,0,MARBLE,.289,12)
    for y in (-.50,0.):
        m.tube([(.093,y,.149),(.093,y+.069,0),(.093,y,-.149),(.093,y-.069,0)],.025,ASH,5,True)


def cresset(m):
    # Opaline lantern glass lives on the emissive mesh in Unreal. Wrap the cap
    # and foot here and leave a clear light well between them.
    m.turn(0,0,-.049,[(0,.181),(.04,.287),(.058,.37),(.097,.401),
                      (.119,.394),(.136,.366),(.162,.293)],BRASS,16)
    m.turn(0,0,.805,[(0,.334),(.044,.37),(.062,.391),(.081,.422),(.099,.392),
                     (.114,.416),(.147,.43),(.183,.37)],BRASS,16)
    m.turn(0,0,1.128,[(0,.136),(.036,.149),(.066,.113),(.132,.089),
                      (.174,.108),(.277,.046),(.303,.082),(.378,.044),(.452,.013)],COPPER,12)
    for a in circle(8):
        r,s=cos(a),sin(a)
        # Applied ribs and upturned volutes at the hip of each copper panel.
        m.tube([(x*r,x*s,z) for x,z in ((.106,1.204),(.184,1.138),(.292,1.054),(.423,.986),
                                         (.477,.992),(.502,1.038),(.476,1.065),(.444,1.041))],
               [.024,.021,.019,.022,.018,.019,.016,.018],COPPER,6,False,(-s,r,0))
        m.turn(.299*r,.299*s,.468,[(0,.023),(.029,.047),(.076,.021)],BRASS,6)
        m.turn(.337*r,.337*s,.752,[(0,.031),(.052,.044),(.089,.036)],BRASS,6)
        m.tube([(x*r,x*s,z) for x,z in ((.189,-.064),(.248,-.166),(.334,-.169),
                                         (.39,-.095),(.365,-.041),(.314,-.025),(.302,.036))],
               [.027,.025,.024,.024,.022,.019,.018],IRON,6,False,(-s,r,0))


def garden_urn(m):
    m.tablet(0,0,0,1.127,1.127,.126,CAP,.047)
    m.turn(0,0,.105,[(0,.504),(.068,.532),(.119,.472),(.166,.362),
                    (.236,.312),(.271,.324),(.298,.348),(.337,.311),(.381,.323),
                    (.45,.498),(.521,.574),(.635,.62),(.721,.611),(.849,.519),
                    (.928,.437),(.969,.464),(1.014,.488),(1.08,.468)],
           ASH,26)
    for a in circle(16):
        r,s=cos(a),sin(a)
        m.tube([(x*r,x*s,z) for x,z in ((.329,.493),(.48,.546),(.619,.68),
                                         (.626,.797),(.597,.898),(.487,1.002),(.449,1.045))],
               [.029,.044,.05,.057,.061,.037,.018],CAP,5,False,(-s,r,0))
    m.turn(0,0,1.174,[(0,.423),(.052,.399),(.072,.329),(.135,.236),(.189,.095),
                      (.238,.073),(.291,.112),(.379,.072),(.408,.013)],CAP,16)
    for s in (-1,1):
        m.tube([(0,s*y,z) for y,z in ((.481,1.105),(.588,1.188),(.73,1.188),(.797,1.041),
                                      (.72,.867),(.533,.674))],.051,ASH,8)


def skyline(m):
    # Perched gable crest beside the crown finial. A series of lead bands
    # on the taper of the spire and a finely curled openwork cross.
    for a in circle(4):
        x,y=cos(a),sin(a)
        m.tube([(x*r,y*r,z) for z,r in ((0,.03),(.367,.079),(.663,.184),(.859,.331),
                                        (1.153,.453),(1.255,.501),(1.252,.605),(1.156,.61),
                                        (1.114,.554))],
               [.041,.05,.063,.051,.044,.028,.035,.034,.019],COPPER,6,False,(-y,x,0))
        m.tube([(x*r,y*r,z) for z,r in ((1.38,.078),(1.376,.487),(1.452,.645),(1.543,.531),(1.56,.04))],
               [.033,.033,.023,.031,.04],BRASS,6,False,(-y,x,0))
        m.turn(x*.418,y*.418,1.411,[(0,.046),(.115,.103),(.23,.042)],BRASS,6)
    m.turn(0,0,.743,[(0,.116),(.053,.18),(.172,.14),(.249,.078),(.68,.094),
                     (.726,.129),(.825,.098),(1.161,.103),(1.286,.201),(1.404,.109),
                     (1.514,.083),(1.615,.094),(1.86,.014)],BRASS,12)


def build():
    """Return standalone static meshes, leaving scene export to the caller."""
    result={}
    for name,author in (("Portal",portal), ("Canopy",canopy), ("ArchFrame",arch_frame),
                        ("StringCourse",string_course), ("Cresset",cresset),
                        ("GardenUrn",garden_urn), ("Skyline",skyline)):
        m=Carving()
        author(m)
        obj=m.finish(name)
        result[name]=[obj]
    return result
