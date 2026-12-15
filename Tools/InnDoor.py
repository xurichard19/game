"""Studded oak leaves inside a plain moulded stone arch, facing local +X."""
from math import cos, sin, sqrt
from random import Random
from Keep import circle, pointed

DEEP = '33_34_28_24'
IRON = '34_72_70_67'
WORN = '34_123_120_113'
SCALE = '34_51_49_46'
STONE = '32_130_129_125'
SHADE = '32_89_90_88'
CAP = '32_148_145_137'
COLORS = (STONE,'32_139_136_128','32_113_113_112','32_134_131_124')
SPRING = 1.81


def _boss(m, y, z, profile, mat, facets=10):
    m.loft([[(x,y+r*cos(a),z+r*sin(a)) for a in circle(facets)] for x,r in profile],mat)


def _stud(m, rng, x, y, z, r=.015):
    # Slight flats left by the heading tool, bright on the crown.
    r*=rng.uniform(.88,1.1)
    _boss(m,y,z,[(x-.009,r*.91),(x+.003,r),(x+r*.57,r*.71),(x+r*.73,r*.34)],
          rng.choice((IRON,IRON,'34_97_93_86')),rng.choice((6,7,8)))


def _hinge(m,rng,z,tip):
    # The thin edge of the drawn strap turns into a rolled eye at the jamb.
    edge=((tip,0),(tip+.054,.033),(tip+.099,.024),(.48,.033),(.59,.046),(.704,.051))
    outline=edge+tuple((y,-r) for y,r in reversed(edge[1:]))
    m.loft([[(x,y,z+r*f) for y,r in outline]
            for x,f in ((.104,.96),(.135,1),(.142,.88))],SCALE)
    m.turn(.143,.706,z-.105,[(0,.016),(.013,.026),(.033,.027),(.04,.024),
           (.048,.029),(.154,.029),(.158,.024),(.177,.026),(.194,.022),
           (.201,.014)],IRON,16)
    for dz in (-.072,.055):
        m.turn(.143,.706,z+dz,[(0,.027),(.006,.031),(.013,.031),(.016,.027)],WORN,14)
    for i in range(4):
        y=tip+.056+(.568-tip)*i/3
        _stud(m,rng,.142,y,z+rng.uniform(-.003,.003),.017)


def _hardware(m,rng):
    # A single ring falls against an iron striking stud on the right leaf.
    y,z=-.201,1.359
    plate=((-1,-.67),(-.55,-.93),(0,-1),(.55,-.93),(1,-.67),
           (1,.67),(.55,.93),(0,1),(-.55,.93),(-1,.67))
    m.loft([[(x,y+.078*s*u,z+.112*s*v) for u,v in plate]
            for x,s in ((.103,1),(.129,1),(.134,.94))],SCALE)
    for dz in (-.076,.076):
        _stud(m,rng,.134,y,z+dz,.013)
    _boss(m,y,z,[(.125,.048),(.144,.049),(.152,.042),(.158,.026),(.188,.023)],IRON,20)
    for side in (-1,1):
        m.tube([(.188,y+side*d,z) for d in (0,.021,.026,.029,.031)],
               [.023,.023,.025,.022,.015],IRON,14)
    ring=[(.17+.018*sin(a),y+.079*cos(a),z-.086+.086*sin(a)) for a in circle(40)]
    m.tube(ring,[.011+.006*max(0,-sin(a))**6 for a in circle(40)],'34_104_101_94',10,True)
    _boss(m,y,z-.172,[(.107,.028),(.129,.03),(.137,.023),(.141,.012)],WORN,14)

    # Drawbolt across the centre seam. Its handle hangs on the moving side.
    for u in (.095,-.064,-.297):
        m.tablet(.118,u,.956,.035,.069,.145,SCALE,.007)
        for dz in (-.054,.054):
            _stud(m,rng,.135,u,1.028+dz,.011)
        m.tube([(.132,u,.999),(.16,u,.999),(.176,u,1.011),
                (.176,u,1.043),(.16,u,1.055),(.132,u,1.055)],.011,IRON,9,axis=(0,1,0))
    m.tube([(.149,t,1.027) for t in (-.369,-.364,-.352,-.347,.13,.147)],
           [.014,.023,.023,.017,.017,.011],WORN,12)
    m.tube([(.149,-.247,1.027),(.202,-.247,1.027),(.216,-.246,1.014),(.216,-.245,.913)],
           [.013,.013,.012,.014],IRON,10,axis=(0,1,0))
    m.turn(.216,-.245,.886,[(0,.008),(.009,.021),(.021,.023),(.033,.014)],WORN,12)


def _leaf(m,rng):
    # Split boards run right up to the head. Slightly irregular arrises and
    # short checks at the wet foot break up the repeated vertical grain.
    joints=[.004]+[.148*k+rng.uniform(-.018,.018) for k in range(1,5)]+[.745]
    for a,b in zip(joints,joints[1:]):
        a+=.002
        d=rng.uniform(.111,.118)
        foot=rng.uniform(.205,.213)
        def top(t):
            return SPRING+sqrt(.878**2-(t+.124)**2)
        rings=[]
        for x,w in ((.055,0),(d-.007,0),(d,.005)):
            rings.append([(x,a+w,foot+w),(x,b-w,foot+w)]+
                         [(x,t,top(t)) for t in (b-w,(a+b)*.5,a+w)])
        m.loft(rings,rng.choice(('33_115_87_63','33_106_82_63','33_99_77_60','33_111_89_69')))
        for i in range(rng.randint(1,3)):
            y=rng.uniform(a+.019,b-.019)
            height=rng.uniform(.054,.249)
            path=[(d-.001,y+rng.uniform(-.004,.004),foot+t*height) for t in (.045,.26,.49,.89,1)]
            m.tube(path,[.004,.003,.0025,.002,.0012],DEEP,5)
        for h in (.663,1.508,1.929):
            y=(a+b)*.5+rng.uniform(-.01,.01)
            if y<.56 or h<1.8:
                _stud(m,rng,d,y,h+rng.uniform(-.006,.006),.014)
    _hinge(m,rng,.431,.049)
    _hinge(m,rng,1.027,.368)
    _hinge(m,rng,1.734,.049)


def _tread(m,front,width,low,top,rng):
    # The nosing is chipped and worn down at the centre by foot traffic.
    rings=[]
    for z,b in ((low,.015),(low+.022,0),(top-.022,0),(top,.019)):
        r=width-b
        rim=[(-.02,-r,z)]
        for i in range(17):
            t=(i-8)/8
            wear=(1-t*t)**4
            x=front-b-.012*wear-rng.uniform(0,.008)
            rim.append((x,r*t,z-wear*.009+rng.uniform(-.002,.002)))
        rim.append((-.02,r,z))
        rings.append(rim)
    m.loft(rings,STONE)


def _jamb(m,rng):
    # Deep rebates and battered corners on the exposed edges of the jambs.
    m.tablet(.125,.966,.007,.255,.471,1.8,SHADE)
    for i in range(6):
        x=rng.uniform(.373,.4)
        chip=rng.uniform(.01,.042)
        rings=[]
        for h,b in ((0,.014),(.023,0),(.267,0),(.288,.014)):
            corner=chip if h<.025 else .012
            rings.append([(u,y,.3*i+h) for u,y in
                          ((.03,.726+b),(.22-b,.726+b),(.266-b,.772+b),(.266-b,.843+b),
                           (.344-b,.843+b),(x-b,.91+b+corner),(x-b,1.153-b),
                           (.337-b,1.199-b),(.03,1.199-b))])
        m.loft(rings,rng.choice(COLORS))
    m.tablet(.244,.963,-.022,.431,.536,.244,SHADE,.028)
    m.tablet(.234,.963,.173,.454,.555,.082,STONE,.014)
    m.tablet(.209,.967,1.685,.412,.508,.088,STONE,.012)
    m.tablet(.22,.967,1.744,.446,.526,.066,CAP,.016)

    # Individually cut voussoirs with a continuous drip mould. Vary the
    # depth of the chamfers where the rain has eaten into the stone.
    def voussoir(t,u,x):
        y,h=pointed(.713+.508*u,.834+.668*u,t)
        return (x,y,SPRING+h)
    for i in range(10):
        x=rng.uniform(.369,.402)
        rings=[]
        nick=rng.uniform(.005,.065)
        for t,ch in ((.008,.017),(.072,0),(.5,0),(.93,0),(.992,.017)):
            c=nick if t<.1 else .015
            rings.append([voussoir((i+t)/10,u,d) for u,d in
                          ((0,.024),(0,.202),(.109,.255),(.255,.255),(.255,.315-ch),
                           (.395+c,x-ch),(.866,x-ch),(.97,.313-ch),(1,.281-ch),(1,.024))])
        m.loft(rings,rng.choice(COLORS))
    for x,r,h,d,mat in ((.238,.788,.929,.027,STONE),(.337,1.178,1.439,.046,CAP)):
        path=[(x,*pointed(r,h,i/32)) for i in range(33)]
        m.tube([(x,y,z+SPRING) for x,y,z in path],d,mat,10)


def door(m):
    rng=Random(12431)
    first=len(m.p)
    _tread(m,.759,1.145,-.051,.116,rng)
    _tread(m,.525,.979,.099,.204,rng)
    m.tablet(.072,0,.19,.028,1.50,1.66,DEEP,.004)
    arc=[pointed(.737,.875,i/24) for i in range(25)]
    head=arc+[(-y,h) for y,h in reversed(arc[:-1])]
    m.loft([[(x,y,SPRING+h) for y,h in head] for x in (.054,.08)],DEEP)
    for side in (-1,1):
        base=len(m.p)
        _leaf(m,rng)
        _jamb(m,rng)
        for i in range(base,len(m.p)):
            x,y,z=m.p[i]
            m.p[i]=(x,side*y,z)
    _hardware(m,rng)
    for i in range(first,len(m.p)):
        x,y,z=m.p[i]
        m.p[i]=(x,y+2.4,z)
