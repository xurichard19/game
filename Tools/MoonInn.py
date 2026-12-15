"""An unmarked High Wynd tenement, facing local +X. Its origin is the foot of the street wall."""
from math import cos, pi, sin
from random import Random
from Keep import Carving, circle
import InnBay, InnDoor, InnGarden, InnRoof, InnStores, WyndMasonry

OAK = "33_114_83_58"
WALNUT = "33_86_61_43"
BRASS = "25_157_109_57"
IRON = "34_67_60_52"
LEAD = "34_42_40_39"


def courses(m):
    # Local whinstone. A broken arris exposes the mortar between courses.
    rng=Random(991)
    # A pocket behind the shop glass allows real depth at an oblique angle.
    for a,b,base,top in ((-5.,5.,-.108,.911),(-5.,-3.119,.911,2.582),
                         (-1.361,5.,.911,2.582),(-5.,5.,2.582,7.152)):
        m.tablet(-.154,(a+b)*.5,base,.32,b-a,top-base,"32_91_85_75",.008)
    palette=("32_112_114_115","32_119_118_113","32_96_98_96",
             "32_126_122_115","32_109_110_107","32_116_118_120")
    def stone(y0,y1,z0,z1):
        x=rng.uniform(.027,.073)
        narrow=min(y1-y0,z1-z0)
        e=min(narrow*.096,rng.uniform(.008,.022))
        c=[min(narrow*.225,rng.uniform(.012,.067)) for _ in range(4)]
        pitch=rng.uniform(-.078,.076)
        slide=rng.uniform(-.013,.013)
        rings=[]
        for depth,b in ((-.06,0.),(x-e,0.),(x,e),(x+.002,e+.014)):
            l,r=y0+b,y1-b
            f,t=z0+b,z1-b
            ring=((l+c[0],f),(r-c[1],f),(r,f+c[1]),(r,t-c[2]),
                  (r-c[2],t),(l+c[3],t),(l,t-c[3]),(l,f+c[0]))
            rings.append([(depth+(z-z0)*pitch+rng.uniform(-.006,.006),
                           y+rng.uniform(-.003,.003),z+rng.uniform(-.003,.003)+
                           slide*((y-y0)/(y1-y0)-.5)) for y,z in ring])
        # A chipped corner occasionally breaks through the hammer-dressed edge.
        if rng.random()<.65:
            corner=rng.randrange(8)
            d,y,z=rings[2][corner]
            rings[2][corner]=(d-rng.uniform(.007,.021),y,z)
        m.loft(rings,rng.choice(palette))

    # Overlap the back of the timber casing, never the glass or the oriel.
    for lo,hi,count in ((-.096,.82,3),(.82,2.63,6),(2.63,3.78,4),
                        (3.78,4.59,3),(4.59,6.69,7),(6.69,7.14,2)):
        z=lo
        for i in range(count):
            top=hi if i+1==count else lo+(hi-lo)*(i+1)/count+rng.uniform(-.03,.03)
            spans=[(-5.,5.)]
            if lo in (.82,4.59): spans=[(-5.,-3.166),(-1.315,5.)]
            if lo==4.59: spans[-1:]=[(-1.315,-.28),(3.48,5.)]
            for a,b in spans:
                while b-a>.13:
                    end=a+rng.uniform(.274,.864)
                    if end>b-.238: end=b
                    if top-z>.258 and end-a>.375 and rng.random()<.18:
                        bed=rng.uniform(z+.114,top-.114)
                        stone(a+.004,end-.004,z+.004,bed-.004)
                        stone(a+.004,end-.004,bed+.004,top-.004)
                    else:
                        stone(a+.004,end-.004,z+.004,top-.004)
                    a=end
            z=top


    # Return the courses down the exposed end of the building to the next house.
    first=len(m.p)
    for i in range(25):
        a=0.
        while a<2.35:
            b=a+rng.uniform(.46,.85)
            if b>2.24: b=2.48
            stone(a+.004,b-.004,.286*i-.043,.286*i+.237)
            a=b
    for i in range(first,len(m.p)):
        x,y,z=m.p[i]
        m.p[i]=(-y,-4.99-x,z)


def lights(m):
    # Only the ground floor and one side of the oriel catch the hearth light.
    def pane(a,b,bottom,top,material):
        u,v=b[0]-a[0],b[1]-a[1]
        m.loft([[(a[0]+s*u-d*v,a[1]+s*v+d*u,z) for s,d in
                 ((0,0),(1,0),(1,.012),(0,.012))] for z in (bottom,top)],material)
    pane((-.242,-3.166),(-.242,-1.313),.884,2.619,"42_126_85_49")
    for z in (.905,2.56):
        m.tablet(-.063,-2.24,z,.379,1.829,.043,WALNUT,.006)
    for s in (-1,1):
        m.tablet(-.088,-2.24+s*.872,.899,.363,.075,1.719,WALNUT,.007)
    # A physical shelf can occlude different lights as the player passes.
    m.tablet(-.122,-2.24,1.086,.203,1.773,.038,WALNUT,.005)
    for i,(y,r,h) in enumerate(((-2.539,.074,.246),(-2.372,.062,.33),
                               (-1.873,.086,.224),(-1.567,.063,.315))):
        m.turn(-.123,y,1.124,[(0,r*.8),(.019,r),(.48*h,r),(.61*h,r*.86),
                           (.69*h,r*.34),(.91*h,r*.31),(.932*h,r*.431),(h,r*.407)],
               "35_53_57_42" if i%2 else "35_72_49_34",12)
    bay=[(-.014,-.242),(1.012,.485),(1.012,2.713),(-.014,3.438)]
    for a,b in zip(bay,bay[1:]):
        pane(a,b,4.617,6.625,"42_74_53_39" if a[1]>.4 else "42_41_45_47")
    for x,y in bay[1:3]:
        m.tablet(x+.051,y,4.582,.139,.161,2.057,WALNUT,.014)

    # The inn lantern uses the same pierced shell as the street lamps but
    # with a hand forged bracket and blackened fittings.
    start=len(m.p)
    WyndMasonry.lantern(m)
    m.materials=[IRON if c.startswith('25_') else c for c in m.materials]
    for i in range(start,len(m.p)):
        x,y,z=m.p[i]
        m.p[i]=(.593+x*1.4457,.9+y*1.4457,2.14+z*1.4457)
    m.tablet(.083,.9,2.51,.103,.132,.609,IRON,.023)
    m.tablet(.347,.9,2.995,.723,.057,.043,IRON,.009)
    for z in (2.564,2.881,3.069):
        m.tube([(.127,.9,z),(.148,.9,z),(.153,.9,z)],[.021,.018,.012],BRASS,10,axis=(0,1,0))
    m.tube([(.13,.9,2.629),(.192,.9,2.765),(.31,.9,2.859),(.495,.9,2.982)],
           [.036,.025,.019,.02],IRON,8,axis=(0,1,0))
    m.tube([(.593+.038*cos(t),.9,2.983+.047*sin(t)) for t in circle(24)],
           .009,BRASS,7,True,(0,1,0))
    m.turn(.668,.9,2.952,[(0,.008),(.025,.027),(.076,.039),(.12,.021),(.181,.004)],BRASS,12)


def drain(m):
    # A patinated downpipe bends around the jetty and empties by the casks.
    x,y=.275,-4.825
    metal="38_75_78_71"
    path=[(.483,y,.093),(.395,y,.10),(.302,y,.161),(x,y,.232),
          (x,y,6.931),(.308,y,7.049),(.496,y,7.237),(.517,y,7.378),(.517,y,10.59)]
    m.tube(path,.064,metal,16,axis=(0,1,0))
    for h in (.38,1.765,3.273,4.948,6.49,7.89,9.84):
        p=x if h<7 else .517
        m.turn(p,y,h,[(0,.065),(.011,.075),(.02,.075),(.024,.071),(.057,.071),
                       (.061,.076),(.074,.076),(.084,.064)],IRON,18)
        m.tablet(p-.09,y,h+.012,.18,.038,.046,IRON)
    m.tube([(.478,y,.094),(.49,y,.093),(.509,y,.09)],[.063,.076,.075],metal,16,axis=(0,1,0))
    m.tube([(.51,y,.09),(.512,y,.09)],.058,LEAD,16,axis=(0,1,0))

    # Cast shoe and patched joints below the little counting-room roof.
    # The shoe turns out beside the wash bench, away from the doorway.
    y=-.848
    path=[(.566,y,.128),(.481,y,.148),(.361,y,.208),(.282,y,.307),
          (.267,y,.417),(.248,y,1.899),(.255,y,2.55),(.294,-.643,2.842),
          (.338,-.598,3.341),(.955,-.574,3.827),(1.087,-.593,4.041),
          (1.107,-.609,6.579),(1.251,-.713,6.809)]
    m.tube(path,.084,LEAD,14,axis=(0,1,0))
    for x,v,z in ((.267,y,.49),(.252,y,1.423),(.255,y,2.451),(.331,-.606,3.215),
                  (1.087,-.594,4.215),(1.102,-.604,5.941)):
        m.turn(x,v,z,[(0,.082),(.017,.103),(.04,.111),(.062,.094),(.126,.096),
                       (.132,.107),(.15,.107),(.169,.083)],metal,14)
        if z<3.5:
            m.tablet(x*.5,v,z+.074,x,.069,.067,IRON,.006)
        else:
            m.tablet(x,v-.114,z+.058,.067,.241,.07,IRON,.007)
    for off in (0,.042):
        m.tube([(.456+off,y,.159),(.481+off,y,.15)],.102,IRON,12,axis=(0,1,0))
    m.tube([(.563,y,.128),(.571,y,.126)],.067,"34_17_18_17",14,axis=(0,1,0))


def yard(m):
    """Small wash stand on two pegged trestles. The ground slopes with the street."""
    InnStores.stores(m)
    board="33_80_69_56"
    rail="33_71_59_49"
    for y in (-.568,.481):
        for side in (-1,1):
            # Splay the feet, mortise the stretcher into each post.
            x=.488+side*.151
            rings=[]
            for z,r in ((-.005,.042),(.026,.047),(.315,.042),(.701,.048)):
                rings.append([(x+side*(.048-.065*z)+a*r,y+b*r,z)
                              for a,b in ((1,.87),(.87,1),(-.87,1),(-1,.87),
                                          (-1,-.87),(-.87,-1),(.87,-1),(1,-.87))])
            m.loft(rings,rail)
        m.tablet(.49,y,.663,.492,.102,.084,rail,.006)
        m.tablet(.49,y,.217,.481,.063,.069,board,.004)
    m.tablet(.491,-.044,.241,.081,1.26,.091,rail,.005)
    rng=Random(618)
    for i,tint in enumerate((board,"33_91_78_65","33_87_75_63")):
        # Weathered, slightly wavy edges where the forearms rest.
        x=.315+.174*i
        rings=[]
        for j in range(21):
            y=-.044+(j-10)*(.0698-.0009*i)
            wear=rng.uniform(.006,.021) if j in (0,20) else rng.uniform(.002,.007)
            r=.085-rng.uniform(0,.002)
            rings.append([(x+a,y,.798-b) for a,b in
                         ((-r,.049),(-r,wear),(-r+wear,0),(r-wear,0),
                          (r,wear),(r,.051),(r-.007,.058),(-r+.009,.058))])
        m.loft(rings,tint)
    for y in (-.569,.482):
        for x in (.316,.494,.666):
            m.turn(x,y,.795,[(0,.009),(.004,.009),(.006,.006)],IRON,9)

    # Uneven lip, throwing lines, dark slip and the narrow meniscus of standing water.
    x,y,z=.498,.127,.798
    profile=[(0,.101),(.004,.113),(.012,.112),(.017,.102),(.025,.124),
             (.046,.155),(.067,.179),(.089,.198),(.113,.212),(.119,.214),
             (.124,.219),(.131,.218),(.134,.213),(.132,.205),(.123,.201),
             (.113,.2),(.084,.18),(.067,.163),(.046,.138),(.029,.103),(.024,.061)]
    m.loft([[(x+cos(t)*r,y+sin(t)*r,z+h*(1.+.013*sin(5*t)+.011*sin(3*t+.71)))
             for t in circle(64)] for h,r in profile],"35_102_74_52")
    m.turn(x,y,z+.069,[(0,.174),(.011,.181),(.017,.181),(.014,.173),(.014,.151)],
           "41_39_49_49",64)

    # A damp coarse rag sags off the leading edge in irregular pleats.
    rows=[]
    for i in range(35):
        t=i/34
        row=[]
        for j in range(29):
            u=j/28-.5
            wave=sin(17*u+2.83*t+1.23*sin(u*6))+.48*cos(39*u-5.65*t)+.27*sin(61*u+9*t)
            d=.71*t-.374+.153*u+.019*sin(u*7)+t**6*rng.uniform(-.007,.008)
            a=min(1,max(0,d/.036))*pi*.5
            drop=max(0,d-.036)
            fold=(.007+.037*drop)*wave
            px=.733+min(0,d)+(.026+fold)*sin(a)+.017*drop
            py=-.351+(.315+.105*t)*u+.056*sin(4*t+.8*u)+.043*drop
            pz=.787+(.024+fold)*cos(a)-drop+.006*sin(11*u+5*t)
            row.append((px,py,pz))
        rows.append(row)
    k=len(m.p)
    for row in rows: m.p.extend(row)
    for i in range(34):
        for j in range(28):
            a=k+i*29+j
            rag="44_98_95_81" if i>22 else "36_98_95_81"
            m.face((a,a+29,a+30,a+1),"36_64_67_58" if i==32 or j in (0,27) else rag)
    # The ragged edge is baked with the stand, with no live cloth solver.
    for x,y,z in rows[-1]:
        for _ in range(rng.randrange(1,4)):
            v=y+rng.uniform(-.006,.006)
            m.tube([(x,y,z),(x+.003,v,z-.007),(x+rng.uniform(-.005,.007),v,z-rng.uniform(.009,.03))],
                   [.0018,.0013,.0006],"36_80_75_63",4)


def walk(m):
    """Wet, cambered flags cut to the existing kerb. The collision bed stays flat."""
    rng=Random(93167)
    def edge(y):
        t=min(1.,max(0.,(-2.6-y)/8.))
        return 1.437-1.39*t*t*(3.-2.*t)
    for i in range(20):
        y0=5.2-i*.52
        y1=y0-.52
        cuts=[0.,rng.uniform(.244,.394),rng.uniform(.594,.782),1.]
        for a,b in zip(cuts,cuts[1:]):
            # Each run ends on the same bond at the outside lip.
            rings=[]
            height=rng.uniform(.001,.005)
            for z,inset in ((-.012,.002),(-.003,.003),(height,.012)):
                ring=[]
                for u,y,dx,dy in ((a,y1,1,1),(b,y1,-1,1),(b,y0,-1,-1),(a,y0,1,-1)):
                    x=-.02+u*(edge(y)+.02)
                    for j in ((1,0) if dx==dy else (0,1)):
                        chip=rng.uniform(.012,.034)
                        if rng.random()<.08: chip+=.036
                        ring.append((x+dx*(inset+(1-j)*chip),y+dy*(inset+j*chip),z+rng.uniform(-.001,.001)))
                rings.append(ring)
            v=rng.randint(103,143)
            m.loft(rings,f"43_{v+4}_{v}_{v-7}")
    # Broken willow leaves and a few sprigs collect where people seldom tread.
    for y in (-4.18,-3.16,-2.83,-1.18,-.23,1.081,3.874,4.56):
        for i in range(14):
            a=rng.uniform(-pi,pi)
            x=.206+rng.random()**3*.49
            h=rng.uniform(.006,.01)
            t=y+rng.uniform(-.29,.29)
            r=rng.uniform(.028,.078)
            c,s=r*cos(a),r*sin(a)
            k=len(m.p)
            for u,w,lift in ((0,0,.003),(.42,.155,.004),(.5,0,.008),(.57,-.17,.002),(1,0,.014)):
                m.p.append((x+c*u-s*w,t+s*u+c*w,h+lift))
            color=rng.choice(("30_98_78_39","30_121_77_35","30_53_62_33"))
            m.face((k,k+1,k+2,k+3),color)
            m.face((k+2,k+1,k+4,k+3),color)


def facade(m):
    courses(m)
    lights(m)
    drain(m)
    InnBay.bay(m)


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


def inn():
    result={}
    for name,make in (("MoonInn",facade),("InnDoor",InnDoor.door),("InnRoof",InnRoof.roof),
                      ("InnGarden",InnGarden.garden),("InnStores",yard),("InnWalk",walk)):
        carving=Carving()
        make(carving)
        result[name]=[carving.finish(name)]
    return result


def build():
    return {**inn(), "Supper":[supper(Carving())]}
