"""The Moon inn, facing local +X. Keep emissive glazing and candles in Unreal."""
from math import cos, pi, sin, sqrt
from random import Random
from mathutils import Vector as V
from Keep import Carving, circle, pointed

ASH = "32_139_132_122"
CAP = "32_162_152_137"
SHADE = "32_93_86_79"
OAK = "33_114_83_58"
WALNUT = "33_86_61_43"
GILT = "25_194_141_76"
BRASS = "25_157_109_57"
IRON = "34_67_60_52"
LEAD = "34_42_40_39"


def courses(m):
    # Local whinstone. A broken arris exposes the mortar between courses.
    rng=Random(991)
    m.tablet(-.027,0,-.108,.065,9.997,7.34,"32_78_74_68",.009)
    palette=("32_123_117_110","32_129_122_111","32_111_106_99",
             "32_137_127_116","32_126_121_118","32_134_131_125")
    def stone(y0,y1,z0,z1):
        x=rng.uniform(.031,.061)
        e=rng.uniform(.011,.024)
        c=[rng.uniform(.012,.043) for _ in range(4)]
        rings=[]
        for depth,b in ((-.06,0.),(x-e,0.),(x,e)):
            l,r=y0+b,y1-b
            f,t=z0+b,z1-b
            ring=((l+c[0],f),(r-c[1],f),(r,f+c[1]),(r,t-c[2]),
                  (r-c[2],t),(l+c[3],t),(l,t-c[3]),(l,f+c[0]))
            rings.append([(depth+rng.uniform(-.004,.004),y+rng.uniform(-.003,.003),
                           z+rng.uniform(-.003,.003)) for y,z in ring])
        m.loft(rings,rng.choice(palette))

    # Overlap the back of the timber casing, never the glass or the oriel.
    for lo,hi,count in ((-.096,.82,3),(.82,2.63,6),(2.63,3.78,4),
                        (3.78,4.59,3),(4.59,6.69,7),(6.69,7.22,2)):
        z=lo
        for i in range(count):
            top=hi if i+1==count else lo+(hi-lo)*(i+1)/count+rng.uniform(-.03,.03)
            spans=[(-5.,5.)]
            if lo in (.82,4.59): spans=[(-5.,-3.166),(-1.315,5.)]
            if lo==4.59: spans[-1:]=[(-1.315,-.28),(3.48,5.)]
            for a,b in spans:
                while b-a>.13:
                    end=a+rng.uniform(.384,.81)
                    if end>b-.238: end=b
                    stone(a+.006,end-.006,z+.006,top-.006)
                    a=end
            z=top


def door(m):
    y0,z0=2.4,1.81
    # Split door of arched vertical boards, riveted with scrolling strap hinges.
    m.tablet(.344,y0,-.05,.84,2.27,.166,ASH,.04)
    m.tablet(.227,y0,.103,.57,1.94,.099,CAP)
    for s in (-1,1):
        def top(r):
            return z0+sqrt(.833**2-(r+.083)**2)
        for i in range(6):
            a,b=.004+i*.124,.123+i*.124
            m.loft([[(x,y0+s*r,z) for r,z in
                     [(a,.19),(b,.19),(b,top(b)),(a,top(a))]] for x in (.0,.113)],
                   OAK if i%3 else "33_104_73_49")
            # Small chamfer catches the light on the rim of each plank.
            m.tube([(.112,y0+s*a,.2),(.112,y0+s*a,top(a))],.009,WALNUT,5)
        for k,z in enumerate((.49,1.42,1.86)):
            m.tablet(.135,y0+s*.427,z,.054,.656,.075,LEAD)
            m.turn(.16,y0+s*.708,z-.071,[(0,.044),(.201,.044)],IRON,8)
            for q in (-1,1):
                curve=[(.161,y0+s*(.419-.119*sin(t)),z+.035+q*.121*(1-cos(t)))
                       for t in (5.42*i/20 for i in range(21))]
                m.tube(curve,[.015+.011*(1-i/20)**2+.013*(i/20)**9 for i in range(21)],IRON,8)
            for v in (.119,.325,.524,.664):
                m.tube([(.157,y0+s*v,z+.039),(.184,y0+s*v,z+.039)],[.024,.012],BRASS,6,False,(0,1,0))
        m.tablet(.145,y0+s*.14,.984,.063,.137,.27,LEAD)
        m.rosette(.212,y0+s*.14,1.063,.069,0,BRASS,.19,18)
        m.tube([(.145,y0+s*.14,1.14),(.228,y0+s*.14,1.14)],[.043,.027],GILT,8,False,(0,1,0))
        for z in (.996,1.23):
            m.tube([(.174,y0+s*.14,z),(.192,y0+s*.14,z)],[.012,.008],BRASS,7,False,(0,1,0))

        # Recessed ashlar voussoirs bracket three graduated mouldings.
        m.tablet(.12,y0+s*.963,-.05,.34,.46,1.87,SHADE)
        for i in range(14):
            def corner(u,r,h,x):
                w,z=pointed(r,h,u)
                return (x,y0+s*w,z+z0)
            m.loft([[corner(u,r,h,x) for r,h,x in
                     ((.72,.82,-.04),(.72,.82,.243),(1.21,1.523,.243),(1.21,1.523,-.04))]
                    for u in ((i+.012)/14,(i+.988)/14)], ASH if i%2 else SHADE)
        for j in range(3):
            x,r=.24+.056*j,.777+.178*j
            m.turn(x,y0+s*r,0,[(0,.106),(.29,.111),(.353,.079),(.384,.084),(.439,.066),
                   (1.56,.066),(1.59,.083),(1.63,.076),(1.75,.109),(1.81,.118)],CAP if j%2 else ASH,12,.08)
        for z in (.109,1.74):
            m.tablet(.268,y0+s*.964,z,.448,.588,.102,CAP)
        for t in range(5):
            y=y0+s*(.758+.104*t)
            m.rosette(.495,y,1.792,.041,4,SHADE,.18,16)
        for i in range(19):
            y,z=pointed(.994,1.226,(i+.5)/19)
            m.tube([(.27,y0+s*y,z0+z),(.361,y0+s*y,z0+z),(.398,y0+s*y,z0+z)],
                   [.046,.041,.009],CAP,4,False,(0,1,0))
        for i in range(9):
            y,h=pointed(1.174,1.498,(i+.53)/10)
            m.tube([(.335,y0+s*(y+.123*sin(t)),z0+h+.108*(1.-cos(t)))
                    for t in (0,.46,.88,1.38,1.85,2.3,2.79)],[.04,.036,.032,.022,.03,.061,.027],ASH)
    for x,r,h,d,mat in ((.24,.769,.893,.057,CAP),(.296,.902,1.06,.087,ASH),
                        (.339,1.053,1.33,.052,SHADE),(.361,1.166,1.493,.069,CAP)):
        m.bow(x,y0,z0,r,h,d,mat,18,8)
    m.turn(.34,y0,3.249,[(0,.072),(.131,.12),(.19,.071),(.24,.083),(.44,.012)],CAP,8)


def framed(m,a,b,low,high,lights):
    # Build in the plane of each light, including the two angled oriel returns.
    origin=V((*a,low))
    w=V((*b,low))-origin
    length=w.length
    u=w.normalized()
    n=V((u.y,-u.x,0))
    def rail(d,z,depth,height,mat):
        m.loft([[origin+u*y+n*x+V((0,0,h)) for x,h in
                ((d-depth,z),(d,z),(d,z+height),(d-depth,z+height))]
                for y in (-.064,length+.064)],mat)
    for j in range(lights+1):
        x,y,_=origin+w*(j/lights)
        m.turn(x,y,low-.106,[(0,.108),(.14,.106),(.207,.069),(high-low,.069),(high-low+.08,.106)],OAK,8)
    rail(.127,-.158,.251,.18,OAK)
    rail(.138,high-low-.027,.234,.135,WALNUT)
    rail(.063,(high-low)*.63,.084,.078,WALNUT)
    for s in (-1,1):
        for i in range(-8,15):
            bottom=max(0.,-i*.28)
            end=min(length,(high-low)/1.62-i*.28)
            if end-bottom<.02: continue
            path=[origin+n*.014+u*(t if s>0 else length-t)+V((0,0,1.62*(i*.28+t)))
                  for t in (bottom,end)]
            m.tube(path,.012,LEAD,4,False,n)


def bay(m):
    outline=[(0,-.29),(1.08,.47),(1.08,2.73),(0,3.49)]
    # A carved apron and oak entablature wrap around all three sides.
    for z,d,spread,mat in [(3.83,.153,.13,WALNUT),(3.978,.09,.165,OAK),(4.05,.524,.012,WALNUT),
                          (4.532,.066,.18,OAK),(6.61,.254,.04,OAK),(6.851,.153,.23,WALNUT)]:
        m.loft([[(x+spread,1.6+(y-1.6)*(1+spread*.54),h) for x,y in outline]+
                [(-.036,3.49+spread,h),(-.036,-.29-spread,h)] for h in (z,z+d)],mat)
    for j,(a,b) in enumerate(zip(outline,outline[1:])):
        framed(m,a,b,4.69,6.59,4 if j==1 else 2)
        v=V((*b,0))-V((*a,0))
        norm=V((v.y,-v.x,0)).normalized()
        for i in range(4 if j==1 else 2):
            c=V((*a,4.288))+v*((i+.5)/(4 if j==1 else 2))+norm*.055
            for r,k,mat in ((.234,0,OAK),(.203,4,"33_149_102_65"),(.065,0,BRASS)):
                m.tube([c+(V((0,0,sin(t)))+v.normalized()*cos(t))*(r*(.82+.18*cos(k*t)))
                        for t in circle(28)],.022,mat,5,True,norm)
    for y in (.44,1.1,1.69,3.03):
        m.tablet(.588,y,3.691,1.36,.213,.173,WALNUT)
        # Lift the two braces over the carved door hood.
        lift=.37 if y>1.5 else 0.
        path=[(.07,y,3.039+lift),(.31,y,3.145+lift),(.56,y,3.344+lift*.77),
              (.772,y,3.567+lift*.32),(1.039,y,3.74)]
        m.tube(path,[.138,.112,.093,.125,.155],OAK,8,False,(0,1,0))
        m.turn(1.127,y,3.48,[(0,.044),(.106,.117),(.172,.091),(.221,.118)],OAK,8)
    for y in (-4.74,-.372,3.69,4.82):
        m.tablet(.033,y,3.6,.303,.255,7.4,WALNUT)
        for s in (-1,1):
            if abs(y+s*1.07)<5:
                m.tube([(.076,y,8.82),(.076,y+s*1.07,10.44)],.123,OAK,4)
    for z in (.19,3.76,6.68,10.53):
        if z<1.:
            for y,d in ((-1.94,6.12),(4.34,1.32)): m.tablet(.047,y,z,.289,d,.247,ASH)
        else: m.tablet(.058,0,z,.283,10.,.237,WALNUT)
    for low,high in ((.92,2.56),(4.69,6.59)):
        framed(m,(.025,-3.12),(.025,-1.36),low,high,3)
        m.tablet(.06,-2.24,low-.233,.502,2.184,.168,ASH)
        for y in (-3.257,-1.223):
            m.tablet(.03,y,low-.094,.256,.181,high-low+.247,CAP)
        # Trefoil frieze and sloping drip cap over the glass.
        for z,w,h,mat in ((.086,.32,.131,SHADE),(.207,.37,.074,ASH),(.268,.44,.061,CAP)):
            m.tablet(.102,-2.24,high+z,w,2.287,h,mat)
        for i in range(11):
            y=-3.21+.194*i
            m.rosette(.272,y,high+.148,.077,3,CAP,.167,16)
        for s in (-1,1):
            y=-2.24+s*1.19
            m.turn(.202,y,low-.27,[(0,.063),(.162,.094),(.251,.056),
                   (high-low+.312,.056),(high-low+.352,.104),
                   (high-low+.47,.086),(high-low+.64,.012)],ASH,8)


def heather(m):
    # A glazed stoneware jar with individually curved sprays of bell heather.
    x,y=.46,3.96
    m.turn(x,y,-.015,[(0,.17),(.04,.185),(.06,.175),(.225,.265),(.34,.283),
                     (.412,.223),(.452,.198),(.47,.234),(.509,.217),(.509,.19),
                     (.441,.173)],"35_86_105_95",28)
    for level,r in ((.06,.19),(.337,.282),(.375,.251),(.466,.23)):
        m.tube([(x+r*cos(a),y+r*sin(a),level+.005) for a in circle(32)],
               .007,"35_150_128_83",6,True,(0,0,1))
    m.turn(x,y,.439,[(0,.178),(.012,.178)],"33_49_39_30",15)
    rng=Random(827)
    leaves=("30_51_69_35","30_78_98_50","30_62_87_52","30_96_116_69")
    petals=("31_138_78_133","31_201_138_182","31_167_112_174","31_96_64_135")
    for a in circle(64):
        r=rng.uniform(.065,.384)
        h=rng.uniform(.88,1.18)-r*.77
        bend=rng.uniform(.017,.079)
        start=rng.uniform(.022,.11)
        knots=(0,.16,.36,.64,1.)
        path=[V((x+(start+(r-start)*t)*cos(a),y+(start+(r-start)*t)*sin(a),
                 .442+(h-.442)*sqrt(t)+bend*sin(pi*t))) for t in knots]
        def shoot(t):
            k=next(i for i in range(1,len(knots)) if knots[i]>=t)
            return path[k-1].lerp(path[k],(t-knots[k-1])/(knots[k]-knots[k-1]))
        m.tube(path,[.006,.006,.005,.003,.001],leaves[0],4,False,(0,0,1))
        for j in range(11):
            t=.117+.075*j
            p=shoot(t)
            v=a+j*2.4
            d=V((cos(v),sin(v),rng.uniform(-.28,.78)))*rng.uniform(.045,.096)*(1.13-t*.65)
            w=V((-sin(v),cos(v),0))*rng.uniform(.008,.017)*(1.15-.7*t)
            # Fold each blade around its central vein.
            base=len(m.p)
            b=p+d*.43+V((0,0,.012))
            m.p.extend([p,b-w,b+V((0,0,.006)),b+w,p+d])
            tone=rng.choice(leaves)
            m.face((base,base+1,base+2),tone)
            m.face((base,base+2,base+3),tone)
            m.face((base+1,base+4,base+2),tone)
            m.face((base+2,base+4,base+3),tone)
        if rng.random()>.24:
            for j in range(6):
                p=shoot(.62+j*.074)
                d=V((cos(a+2.4*j),sin(a+2.4*j),1))
                m.tube([p,p+d*.011,p+d*.018],[.006,.013,.007],rng.choice(petals),5,False,(0,0,1))


def chair(m,x,y,yaw):
    # Slanted back stiles and splayed turned legs. Rotate only this chair.
    first=len(m.p)
    m.tablet(0,0,.418,.434,.475,.054,WALNUT)
    for plank in range(-2,3):
        m.tablet(0,plank*.094,.466,.432,.093,.025,OAK if plank%2 else WALNUT,.005)
    for s in (-1,1):
        for t in (-1,1):
            m.tube([(.21*s,.234*t,0),(.193*s,.209*t,.22),(.176*s,.192*t,.443)],
                   [.022,.035,.042],WALNUT,8)
        m.tube([(-.19,s*.204,.449),(-.29,s*.204,1.081)],.032,OAK,12)
        m.turn(-.29,s*.204,1.049,[(0,.034),(.017,.042),(.028,.044),(.035,.031),
                (.049,.042),(.072,.037),(.085,.028),(.093,.008)],WALNUT,14)
        m.tube([(.198,s*.218,.173),(-.198,s*.218,.173)],.019,OAK,6,False,(0,0,1))
    for j in range(-2,3):
        profile=[(0,.018),(.074,.017),(.091,.023),(.117,.014),(.185,.019),
                 (.25,.011),(.36,.012),(.42,.02),(.445,.015),(.47,.022),(.53,.018)]
        m.tube([(-.19-h*.173,j*.067,.45+h) for h,w in profile],[w for h,w in profile],WALNUT,10)
    m.tablet(-.276,0,.933,.071,.443,.101,OAK)
    for dy in (-.152,0,.152):
        m.rosette(-.316,dy,.985,.039,4,BRASS,.157,16)
    for s in (-1,1):
        m.tube([(-.215,s*.202,.451),(-.191,s*.19,.491),(.192,s*.19,.491)],
               [.012,.014,.012],WALNUT,6,False,(0,0,1))
    for k in range(first,len(m.p)):
        a,b,z=m.p[k]
        m.p[k]=(x+a*cos(yaw)-b*sin(yaw),y+b*cos(yaw)+a*sin(yaw),z)


def supper(m):
    chair(m,-.072,.687,-1.36)
    chair(m,.284,-.716,2.14)
    m.turn(0,0,.001,[(0,.262),(.036,.276),(.079,.188),(.166,.091),(.32,.065),
                  (.394,.122),(.423,.118),(.49,.086),(.634,.122),(.702,.288)],OAK,32)
    m.turn(0,0,.689,[(0,.416),(.045,.438),(.078,.414)],WALNUT,64)
    # All finishes share one slot, including the oak and turned brass.
    finish={OAK:'70_128_255_255',WALNUT:'71_128_255_255',BRASS:'51_128_255_255'}
    m.materials=[finish[s] for s in m.materials]
    from SupperLinen import linen
    from SupperSilver import silver
    from SupperOrchard import orchard
    m.uv={}
    linen(m)
    silver(m)
    orchard(m)
    obj=m.finish("Supper")
    mesh=obj.data
    uv=mesh.uv_layers.new(name="Surface")
    for face in mesh.polygons:
        code=int(mesh.materials[face.material_index].name.split('_')[0])
        face.use_smooth=True
        coords=[m.uv[k] for k in face.vertices if k in m.uv]
        if coords:
            # Unwrap the longitude seam behind the fruit and tankards.
            if code in (50,51,52,60,61) and max(coords)[0]-min(coords)[0]>.5:
                coords=[(u+int(u<(.5 if code>=60 else 0.)),v) for u,v in coords]
            (a,b),(c,d),(e,f)=coords
        if not coords or abs((c-a)*(f-b)-(e-a)*(d-b))<1.e-11:
            # Use planar charts on end caps, handles and timber. Every
            # triangle needs an area in UV space to light the weave correctly.
            n=face.normal
            axes=(0,1) if abs(n.z)>.7 else ((1,2) if abs(n.x)>abs(n.y) else (0,2))
            coords=[(m.p[k][axes[0]],m.p[k][axes[1]]) for k in face.vertices]
        for loop,pair in zip(face.loop_indices,coords):
            uv.data[loop].uv=pair
    return obj


def build():
    inn=Carving()
    courses(inn)
    door(inn)
    bay(inn)
    heather(inn)
    return {"MoonInn":[inn.finish("MoonInn")], "Supper":[supper(Carving())]}
