"""High Wynd bedding, kist and drying pegs. Metres, Z=0 on the flags.

The head of each bed is +X. The kist and clothes face -Y, with the back
of the peg rail at Y=0. Other origins are at the centre of the footprint.
"""
from math import cos, exp, pi, sin, sqrt
from random import Random

from Keep import Carving, circle
from ValeCathedral import place
from ValeTrade import OAK, TAR, IRON, SCALE, CORD, axle


FLAX = "36_162_143_110"
TICK = "36_128_111_86"
THREAD = "36_176_151_111"
MADDER = "36_116_49_37"
WOAD = "36_54_72_77"
RUSH = ("36_146_117_70", "36_181_153_95", "36_111_87_54")


def panel(m, nx, ny, sample, dye, edge):
    """Quilt two skins with a single shared selvage, including the corners."""
    layers = []
    for side in (1,-1):
        base = len(m.p)
        for i in range(nx+1):
            m.p.extend(sample(i/nx,j/ny,side) for j in range(ny+1))
        for i in range(nx):
            for j in range(ny):
                k=base+i*(ny+1)+j
                face=(k,k+ny+1,k+ny+2,k+1)
                m.face(face[::side],dye(i,j))
        rim=[i*(ny+1) for i in range(nx)]
        rim+=[nx*(ny+1)+j for j in range(ny)]
        rim+=[i*(ny+1)+ny for i in range(nx,0,-1)]
        rim+=list(range(ny,0,-1))
        layers.append([base+k for k in rim])
    a,b=layers
    for j in range(len(a)):
        m.face((a[j-1],b[j-1],b[j],a[j]),edge)


def nail(m,x,y,z,s=-1):
    axle(m,x,y,z,[(0,.009),(.006*s,.011),(.009*s,.006)],IRON,7)


def frame(m,rng):
    # Short tenons show through the end posts. A split at the foot has
    # been drawn closed with several turns of coarse flax line.
    for s in (-1,1):
        x=s*.983
        for t in (-1,1):
            y=.471*t
            top=(.49 if s<0 else .94)+rng.uniform(-.012,.009)
            m.tablet(x,y,0,.113,.109,top,OAK[0],.012)
            m.tablet(x,y,top-.118,.117,.111,.032,TAR,.005)
            m.tablet(x+s*.057,y,.204,.025,.038,.093,OAK[4],.006)
            for z in (.194,.292,top-.054):
                axle(m,x,y+t*.048,z,[(0,.013),(.011*t,.013),(.015*t,.009)],OAK[2],8)
            if s<0 and t<0:
                for i in range(6):
                    m.tube([(x+.064*cos(a),y+.062*sin(a),.316+i*.009+.006*cos(a))
                            for a in circle(12)],.005,CORD,5,True,(0,0,1))
        for i in range(2 if s<0 else 5):
            m.tablet(x,0,.141+.139*i,.063,.888,.134,rng.choice(OAK),.009)
        m.tablet(x,0,.414 if s<0 else .833,.091,.914,.045,OAK[2],.009)
        m.tablet(0,.47*s,.142,1.922,.064,.178,OAK[1],.009)
        m.tablet(0,.429*s,.184,1.903,.044,.05,TAR,.006)
    for i in range(13):
        m.tablet((i-6)*.142,0,.224,.125,.846,.038,rng.choice(OAK),.006)


def stuffing(a,b,rise):
    edge=(1-a**8)*(1-b**6)
    wrinkle=.009*sin(17*a+5*b)*b**4+.006*sin(19*b+5*a)*a**4
    crown=.016*sin(5*a+1.6*b)*cos(4*b)+.007*sin(13*b-8*a)
    sag=.045*exp(-7*((a+.03)**2+(b+.16)**2))
    fill=.009+rise*edge**.43
    return fill+(crown-sag)*edge+wrinkle, -fill*.89+wrinkle*.4


def ticking(m,pallet,pillow=False):
    # A creased, piped sack. Keep a thin filling at the rolled seam and
    # hollow out the centre where the stuffing has gone flat.
    half,width=(.207,.341) if pillow else (.933,.433)
    base=.005 if pallet else .261
    rise=.091 if pillow else .112
    centre=base+(.269 if pillow else .106)
    def shape(u,v,side):
        a,b=2*u-1,2*v-1
        x=half*a*(1-.04*b**8)+.006*sin(8*b+3*a)
        y=width*b*(1-.058*a**8)+.006*cos(6*a+2*b)
        top,low=stuffing(a,b,rise)
        return x,y,centre+(top+low+side*(top-low))*.5
    n,k=(20,28) if pillow else (42,24)
    colour=FLAX if pillow else TICK
    panel(m,n,k,shape,lambda i,j: colour,CORD)
    rim=[shape(i/n,0,0) for i in range(n)]+[shape(1,j/k,0) for j in range(k)]
    rim+=[shape(1-i/n,1,0) for i in range(n)]+[shape(0,1-j/k,0) for j in range(k)]
    m.tube(rim,.0045,THREAD,5,True,(0,0,1))


def blanket(m,pallet,rng):
    # Map the warp round the near rail. The foot gathers in a heap,
    # while a corner is peeled away from the pillow, exposing the tick.
    base=.005 if pallet else .261
    radius=.144 if pallet else .189
    fall=.054 if pallet else .188
    nx,ny=58,46
    def cloth(u,v,side):
        turn=min(1.,max(0.,(v-.55)/.24))
        free=max(0.,(v-.79)/.21)
        angle=.5*pi*turn
        x=-.867+u*(1.29+.078*cos(5*v+.73)-.165*v**4)
        if pallet:
            x+=.073*(1.-u)-.251*u*(1.-v)**2
        x+=.016*sin(v*11+u*5)+.009*cos(16*v+8*u)
        y=.406-.755*min(1.,v/.55)-radius*sin(angle)
        y+=.048*sin(5*u-1.3)*(1.-min(1.,v/.5))**2
        z=base+.235-radius*(1-cos(angle))
        if pallet:
            y+=.04*turn-.18*(1.-u)**2*max(0.,1.-v/.45)
        drop=fall*(1+.19*sin(8*u)+.15*cos(19*u)+.06*sin(48*u))
        z-=free*drop
        # Bias ripples converge under the fold and open into flutes on the hem.
        ridge=sin(27*u+7*v+1.8*cos(9*v+6*u))+.38*sin(54*u-8*v)
        folds=.015*ridge+.008*sin(18*v+2*sin(15*u))
        folds+=.033*exp(-((v-.44-.19*sin(6*u))/.08)**2)
        folds+=.058*exp(-((u-.88-.034*sin(7*v))/.064)**2)
        folds-=.043*exp(-13*((u-.6)**2+(v-.32)**2))
        folds*=1.-.49*turn
        depth=.017+folds+.009*side
        # A low crease may only drop as far as the straw beneath. Ease
        # off the constraint at the rounded shoulder before the hem falls.
        if turn<.45:
            tick=stuffing(x/.933,max(-1.,min(1.,y/.433)),.112)[0]
            depth=max(depth,(base+.122+tick-z)*(1-turn/.45)+.009*side)
        return x,y-depth*sin(angle),z+depth*cos(angle)

    field,band=(WOAD,"36_104_115_103") if pallet else (MADDER,"36_153_99_63")
    dark="36_63_50_43" if pallet else "36_70_39_36"
    # The two ends have different repairs. Dye follows the cut panels
    # even across a fold, without floating patches above the surface.
    left,row=(11,5) if pallet else (27,15)
    def pattern(i,j):
        if left<=i<left+8 and row<=j<row+6:
            return "36_130_119_96" if pallet else "36_100_73_57"
        if pallet:
            if i in (3,5,49,50,51) or j in (3,40):
                return band
            if i in (2,47,53) or j in (1,42,43):
                return dark
            if i in (7,48,52) or j==41:
                return TICK
            return field
        if i in (3,6,7,51,52,54) or j in (2,42):
            return band
        if i in (1,9,49,56) or j in (0,40,44):
            return dark
        if i in (5,53) or j==43:
            return FLAX
        return field
    panel(m,nx,ny,cloth,pattern,dark)
    # Darning follows the actual nodes along the turned edge of the patch.
    for i in range(left,left+8):
        for j in (row,row+6):
            p=cloth(i/nx,j/ny,1)
            q=cloth((i+1)/nx,j/ny,1)
            m.tube([p,((p[0]+q[0])*.5,p[1],(p[2]+q[2])*.5+.004),q],
                   .002,THREAD,4,axis=(0,0,1))
    for i in range(1,nx,2):
        x,y,z=cloth(i/nx,1,0)
        length=rng.uniform(.018,.049) if not pallet else .014
        m.tube([(x,y,z+.006),(x-.004,y-.006,z-.009),(x+.009,y-.004,z-length)],
               [.004,.004,.001],band,5)


def bed(m,pallet):
    rng=Random(3129 if pallet else 12956)
    if not pallet:
        frame(m,rng)
    ticking(m,pallet)
    with place(m,.674,.012 if pallet else -.047,angle=-.14 if pallet else .17):
        ticking(m,pallet,True)
    blanket(m,pallet,rng)
    # Straw escapes through a burst seam below the bolster.
    h=.11 if pallet else .367
    for i in range(38):
        x=rng.uniform(.41,.67)
        dx=rng.uniform(-.109,.104)
        d=rng.uniform(.048,.122) if not pallet else rng.uniform(.027,.08)
        m.tube([(x,-.403,h),(x+dx*.38,-.43-d*.47,h+rng.uniform(-.023,.022)),
                (x+dx,-.43-d,h+rng.uniform(-.052,.025))],
               [.003,.003,.001],rng.choice(RUSH),4,axis=(0,0,1))


def kist(m):
    rng=Random(6297)
    # Two sled feet. The front is patched with a pale fishplate cut
    # from a spare slat, its nail heads still standing proud.
    for s in (-1,1):
        x=.371*s
        m.tablet(x,0,0,.093,.548,.12,OAK[2],.011)
        for j in range(3):
            h=.084+j*.129
            m.tablet(.471*s,0,h,.053,.545,.126,rng.choice(OAK),.008)
            m.tablet(0,.245*s,h,.916,.052,.125,rng.choice(OAK),.006)
            for side in (-1,1):
                nail(m,.419*side,.267*s,h+.056,s)
        # The bail pivots on two staples driven into each end board.
        for y in (-.103,.103):
            m.tube([(.488*s,y,.319),(.519*s,y,.318),(.519*s,y,.277),(.488*s,y,.277)],
                   .008,IRON,7,axis=(0,1,0))
        m.tube([(.508*s,y,z) for y,z in ((-.119,.298),(-.134,.289),(-.119,.237),
                (-.084,.213),(0,.209),(.084,.213),(.119,.237),(.134,.289),(.119,.298))],
               .011,SCALE,8,True)
    m.tablet(0,0,.073,.945,.516,.054,TAR,.006)
    m.tablet(.199,-.28,.155,.204,.023,.087,OAK[4],.006)
    for x in (.125,.268):
        nail(m,x,-.288,.176)
        nail(m,x,-.288,.223)
    # Shallow camber across the lid. Both iron straps use the same arc.
    def lid(y):
        return .568-.71*y*y
    for i in range(-3,4):
        y=i*.082
        first=len(m.p)
        m.tablet(0,y,0,1.028,.081,.066,rng.choice(OAK),.006)
        m.p[first:]=[(x,v,lid(v)+z-.066) for x,v,z in m.p[first:]]
    for x in (-.354,.354):
        profile=[(-.277,.105),(-.277,.43),(-.297,.492),(-.297,.512)]
        profile+=[(y,lid(y)+.006) for y in (.028*i for i in range(-10,11))]
        profile+=[(.297,.512),(.297,.472),(.276,.446),(.276,.109)]
        rings=[]
        for j,(y,z) in enumerate(profile):
            dy=profile[min(j+1,len(profile)-1)][0]-profile[max(j-1,0)][0]
            dz=profile[min(j+1,len(profile)-1)][1]-profile[max(j-1,0)][1]
            length=sqrt(dy*dy+dz*dz)
            rings.append([(x+u,y-dz*v/length,z+dy*v/length)
                          for u,v in ((-.024,-.009),(-.024,.002),(-.02,.006),
                                      (.02,.006),(.024,.002),(.024,-.009))])
        m.loft(rings,SCALE)
        for z in (.13,.248,.406):
            nail(m,x,-.28,z)
        for y in (-.199,.018,.203):
            m.turn(x,y,lid(y)+.009,[(0,.012),(.008,.011),(.012,.006)],IRON,7)
    # A sprung hasp with no lock left in the staple.
    m.tablet(0,-.274,.317,.145,.019,.139,SCALE,.01)
    m.tablet(0,-.289,.35,.048,.018,.158,IRON,.006)
    m.tube([(-.044,-.29,.479),(.044,-.29,.479)],.016,SCALE,10,axis=(0,1,0))
    m.tube([(0,y,z) for y,z in ((-.291,.366),(-.324,.367),(-.331,.378),
            (-.326,.395),(-.291,.397))],.007,IRON,7)
    for x in (-.053,.053):
        for z in (.337,.434):
            nail(m,x,-.281,z)


def pegs(m):
    m.tablet(0,-.034,1.737,1.42,.068,.151,OAK[0],.011)
    for x in (-.661,.653):
        for z in (1.767,1.852):
            nail(m,x,-.066,z)
    for x in (-.561,-.112,.169,.553):
        m.tube([(x,-.042,1.807),(x,-.136,1.828),(x,-.166,1.839),(x,-.175,1.842)],
               [.022,.018,.026,.018],OAK[4],9,axis=(0,0,1))
    # A striped wool wrap pulled up at two pegs, with a heavy, uneven
    # skirt below. A kitchen cloth hangs from the last peg by one corner.
    for rag in (False,True):
        width=.348 if rag else .669
        nx,ny= (27,29) if rag else (43,41)
        def hanging(u,v,side):
            sag=4*u*(1-u)
            if rag:
                x=.553+(u-.81)*width*(.12+.88*v**.55)
                z=1.866-v*(.792+.132*u)
            else:
                x=-.561+u*.449+(u-.5)*(width-.449)*v**.6
                z=1.866-.152*sag-v*(1.227-.119*sag+.071*cos(5*u))
            fold=sin((21 if rag else 33)*u+1.7*sin(4*v+3*u))
            fold+=.45*sin(49*u-1.35*cos(5*v))+.28*sin(64*u+7*v)
            y=-.119-.039*fold*(.35+.65*v**.4)-.027*sin(3*u+5*v)
            return x+.024*sin(7*v+u)*v,y-side*.006,z+.026*v*fold
        ground="44_163_145_112" if rag else "44_75_84_82"
        stripe=MADDER if rag else TICK
        def pattern(i,j):
            if i in (1,nx-2) or j in (ny-3,ny-5,ny-6):
                return stripe
            return ground
        panel(m,nx,ny,hanging,pattern,ground)
    # Coils of thin cord hang on the spare peg.
    for j in range(5):
        m.tube([(.169+.062*cos(a)+.006*sin(5*a+j),-.085-j*.016+.011*sin(2*a),
                 1.608-.009*j+(.237+.012*j)*sin(a)) for a in circle(28)],
               .007,CORD,6,True,(0,1,0))


def build():
    out={}
    for name,make in (("ValeBoxBed",lambda m: bed(m,False)),
                      ("ValePallet",lambda m: bed(m,True)),
                      ("ValeKist",kist),("ValePegRail",pegs)):
        m=Carving()
        make(m)
        out[name]=[m.finish(name)]
    return out
