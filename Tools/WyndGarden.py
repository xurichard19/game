"""Plants for the Wynd. Real leaves share the two-sided masonry material.

All the irregular growth is baked in Blender. Local +X faces away from
the wall. The ivy hangs from the origin, the urn and tuft sit on it.
"""
from math import cos, sin, tau
from random import Random
from mathutils import Vector as V
from Keep import Carving, circle

X, Y, Z = V((1,0,0)), V((0,1,0)), V((0,0,1))
IVY = ("30_50_81_46", "30_49_83_54", "30_76_103_55", "30_54_90_54",
       "30_92_116_62", "30_60_88_39", "30_68_98_49")
SAGE = ("30_114_137_69", "30_125_144_81", "30_88_119_73", "30_97_124_49")
STEM = "30_87_91_45"
HEATH = ("31_162_105_142", "31_137_88_125", "31_203_138_162", "31_197_158_191")


def ray(angle):
    return X*cos(angle)+Y*sin(angle)


def blade(m, root, long, wide, colour, bend):
    # A folded blade tapering into a curved tip.
    i=len(m.p)
    p=root+.47*long+.19*bend
    m.p.extend([root-wide*.31,root+wide*.31,p+wide,p-bend*.059,p-wide,root+long+bend])
    for tri in ((0,1,3),(3,1,2),(2,5,3),(3,5,4),(4,0,3)):
        m.face([i+j for j in tri],colour)


def ivy_leaf(m,rng,p,direction,normal,size,young,palette=None):
    # Five lobes fold back along radiating veins. Juvenile tips are lighter.
    leaf_uv=getattr(m,"leaf_uv",None)
    if leaf_uv is not None:
        size*=.84
    u=direction.normalized()*size
    v=normal.cross(u).normalized()*size*rng.uniform(.75,1.16)
    n=u.cross(v).normalized()*size
    mid=len(m.p)
    m.p.extend([p+u*.325+n*.091,p,p+u-n*rng.uniform(.03,.17)])
    colour=rng.choice(palette or (SAGE if young else IVY))
    if leaf_uv is not None:
        # Unit length from petiole to tip. Keep the veins attached when
        # leaves fold or when a strand is stretched to fit a high parapet.
        colour="49_"+colour.split("_",1)[1]
        leaf_uv.update({mid:(.325,0.),mid+1:(0.,0.),mid+2:(1.,0.)})
    for s in (-1,1):
        previous=mid+1
        for a,b,h in ((-.053,.206,.02),(-.042,.462,-.036),(.242,.364,.037),
                      (.337,.574,-.041),(.534,.257,.042),(.746,.157,-.018)):
            j=len(m.p)
            if leaf_uv is not None:
                leaf_uv[j]=(a,s*b)
            m.p.append(p+u*a+v*(s*b)+n*(h+rng.uniform(-.031,.037)))
            m.face((mid,previous,j),colour)
            previous=j
        m.face((mid,previous,mid+2),colour)


def vine(m,rng,points,out,length):
    side=Z.cross(out)
    count=len(points)
    m.tube(points,[.0045-.0034*i/count for i in range(count)],"30_84_71_44",4,axis=side)
    for i in range(1,count):
        s=(-1 if i%2 else 1)
        young=i>=count-2
        size=length*rng.uniform(.63,1.15)*(.62 if young else 1.)
        aim=side*s*rng.uniform(.22,1.53)-Z*rng.uniform(.35,1.47)+out*rng.uniform(-.06,.58)
        petiole=points[i]+(out*rng.uniform(.22,.52)+side*s*.26+Z*.17)*size
        m.tube([points[i],petiole],.0016,STEM,3,axis=Z)
        normal=out+Z*rng.uniform(-.17,.44)+side*rng.uniform(-.37,.37)
        ivy_leaf(m,rng,petiole,aim,normal,size,young)


def ivy(m,rng):
    m.leaf_uv={}
    for s,runs in ((1,(1.07,.64,1.49,.93,.48,.34)),(-1,(.83,1.21,.58,.39,.8,.51))):
        bough=[V((-.029,0,0))]
        for j,drop in enumerate(runs):
            y=s*(j+.55)*.087
            start=V((rng.uniform(.055,.106),y,.052*sin(10*y)-j*.012))
            bough.append(start)
            strand=[start]
            phase=rng.uniform(0,tau)
            steps=int(drop/.047)
            for k in range(1,steps+1):
                d=k*drop/steps
                strand.append(start+V((.023*sin(13*d+phase),.044*sin(d*8+phase)+
                                       rng.uniform(-.012,.012),-d)))
            vine(m,rng,strand,X,.105)
            for f in range(1,steps//7+1):
                bud=strand[f*7-4]
                drift=rng.choice((-1,1))
                spray=[bud+V((.021*sin(k*.49)+k*.006,.023*k*drift,-.0038*k*k))
                       for k in range(rng.randint(5,9))]
                vine(m,rng,spray,X,.074)
        m.tube(bough,[.013,.012,.011,.009,.007,.006,.005],"20_79_65_52",6,axis=Z)
        buds=Random(62+s)
        for a,b in zip(bough,bough[1:]):
            for j in range(4):
                p=a.lerp(b,.23*j+.21)
                ivy_leaf(m,buds,p,X*.64+Y*buds.uniform(-1,1)+Z*buds.uniform(-.67,.85),
                         X+Z*.45,buds.uniform(.06,.113),False)
        # Curl the bare ends of three searching shoots back towards the light.
        for k in (1,3,5):
            root=bough[k]
            curl=[root+V((.015*t,s*(.052*t+.042*sin(3*t)),.041*(1-cos(3*t))-.04*t))
                  for t in (j*.181 for j in range(16))]
            m.tube(curl,[.0034-.00017*j for j in range(16)],STEM,3,axis=X)


def blossom(m,head,axis,r):
    # Five cupped petals surrounding a small golden eye.
    u=axis.cross(X).normalized()*r
    v=axis.cross(u).normalized()*r
    for a in circle(5):
        blade(m,head,u*cos(a)+v*sin(a),(v*cos(a)-u*sin(a))*.43,
              "31_239_225_186",axis*r*.34)
    m.tube([head-axis*r*.09,head+axis*r*.24],[.33*r,.21*r],"31_231_167_64",5)


def basin(m,rng):
    # A carved stone tazza with a fluted shell, moulded rim and lead liner.
    m.tablet(0,0,-.008,.382,.382,.049,"14_118_118_108",.012)
    m.turn(0,0,.038,[(0,.175),(.017,.179),(.027,.143),(.04,.102),(.065,.092),
                     (.069,.127),(.077,.128),(.087,.112)],"1_147_137_117",24)
    m.turn(0,0,.123,[(0,.113),(.019,.152),(.057,.211),(.107,.24),(.127,.241)],
           "14_159_146_118",40,.093)
    m.turn(0,0,.247,[(0,.239),(.013,.248),(.025,.259),(.038,.254),(.045,.244),
                     (.045,.21),(.019,.204)],"1_170_160_142",32)
    m.turn(0,0,.267,[(0,.201),(.012,.208)],"20_51_45_31",24)
    for i,a in enumerate(circle(8)):
        out=ray(a)
        fall=rng.uniform(.13,.36)
        rim=[out*r+Z*z for r,z in ((.133,.271),(.19,.304),(.236,.322),(.274,.304))]
        for j in range(1,int(fall/.033)+1):
            rim.append(rim[-1]-Z*.033+out*rng.uniform(-.002,.007)+Z.cross(out)*.013*sin(j*.69+i))
        vine(m,rng,rim,out,.072)
    for i in range(43):
        a=i*2.4
        outward=ray(a)
        root=outward*rng.uniform(.022,.173)+Z*.272
        top=root+outward*rng.uniform(.024,.119)+Z*rng.uniform(.124,.329)
        m.tube([root,root.lerp(top,.56)-outward*.027,top],[.003,.002,.001],STEM,3)
        for k in range(10):
            f=.045+k*.087
            p=root.lerp(top,f)-outward*(.027*min(f/.56,(1.-f)/.44))
            u=ray(a+2.4*k)
            blade(m,p,(u+Z*.79)*(.106-.055*f),Z.cross(u)*(.026-.012*f),rng.choice(IVY+SAGE),-Z*.061)
        if i%3==0:
            blossom(m,top,(outward*.81+Z).normalized(),rng.uniform(.019,.035))
        elif i%3==1:
            for j in range(12):
                stem=top+Z*(j*.008)
                bud=stem+ray(2.4*j)*(.015-.00065*j)+Z*.008
                m.tube([stem,bud],[.004,.008],rng.choice(HEATH),4)
            m.tube([top,top+Z*.093],.0016,STEM,3)


def tuft(m,rng):
    for i in range(79):
        u=ray(i*2.4)
        root=u*rng.uniform(.005,.066)-Z*.009
        blade(m,root,Z*rng.uniform(.065,.193)+u*.025,Z.cross(u)*rng.uniform(.002,.005),
              rng.choice(IVY+SAGE),u*rng.uniform(.016,.079)-Z*.04)
    for i in range(11):
        u=ray(i*2.4)
        head=u*rng.uniform(.036,.113)+Z*rng.uniform(.054,.146)
        m.tube([-Z*.004,head*.56+Z*.017,head],.0016,STEM,3)
        if i%4==0:
            blossom(m,head,(Z+u*.34).normalized(),.014)
        else:
            for a in circle(3):
                ivy_leaf(m,rng,head,ray(a+i)-Z*.31,Z,.032,False)


def fallen(m,rng):
    # Last autumn's blackthorn leaves, caught along the rain channels.
    russet=("30_101_53_31","30_147_86_33","30_152_106_39","30_109_64_25","30_89_73_28")
    for i in range(16):
        a=rng.random()*tau
        p=V((rng.uniform(-.26,.26),rng.uniform(-.073,.073),.012+rng.uniform(-.003,.003)))
        ivy_leaf(m,rng,p,ray(a)+Z*rng.uniform(.03,.27),Z,rng.uniform(.046,.103),False,russet)


def wall_ivy():
    m=Carving()
    ivy(m,Random(935))
    obj=m.finish("WyndIvy")
    mesh=obj.data
    uv=mesh.uv_layers.new(name="Leaf")
    for face in mesh.polygons:
        if mesh.materials[face.material_index].name.startswith("49_"):
            for k in face.loop_indices:
                uv.data[k].uv=m.leaf_uv[mesh.loops[k].vertex_index]
    return obj


def build():
    assets={"WyndIvy":[wall_ivy()]}
    for name,grow in (("WyndUrn",basin),("WyndTuft",tuft),("WyndLeaves",fallen)):
        m=Carving()
        grow(m,Random(935))
        assets[name]=[m.finish(name)]
    return assets
