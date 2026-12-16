"""Rain-bent grasses, bracken and ling on the verge. Lengths in metres.

The patches run along local X. Fine leaves use the two-sided wet-leaf finish.
Their crowns overlap but all roots enter a shallow strip below the ground plane.
"""
from math import sin, cos, tau
from random import Random

from Keep import Carving
from WyndGarden import blade, ray, Z


def bent(m, rng):
    # Several tillers share each stool. The tallest carry loose panicles
    # above the shorter, rolled and drooping leaves of the previous year.
    green = ("30_92_103_51", "30_65_84_49", "30_95_105_56", "30_73_92_43",
             "30_84_87_47", "30_108_106_60", "30_119_105_68", "30_72_75_47")
    straw = ("30_160_143_96", "30_130_118_75", "30_141_121_78")
    wind = ray(.45)
    for x, y, size in ((-.63,-.09,.66), (-.49,.19,.82), (-.22,.02,.98),
                       (.09,-.21,.78), (.17,.13,1.17), (.45,-.07,.91), (.68,.13,.47)):
        base = ray(0)*x+ray(tau/4)*y
        for i in range(41):
            out = ray(i*2.4+rng.random())
            age = rng.random()
            foot = base+out*(age*.14)-Z*.076
            reach = size*rng.uniform(.32,.54)
            bend = (out*(.21+.55*age)+wind*.24)*reach-Z*(reach*.69*age**3)
            wide = Z.cross(ray(i*2.4+rng.uniform(-.93,1.25)))*rng.uniform(.005,.012)
            blade(m, foot, Z*(reach+.076)+out*(age*.05), wide, rng.choice(green), bend)
        for i in range(2):
            out = ray(rng.random()*tau)
            foot = base+out*.045
            length = size*rng.uniform(.49,.73)
            sweep = (out*.22+wind*.36)*length
            path = [foot+Z*(t*length)+sweep*t*t for t in (-.23,.34,.67,.89,1.)]
            m.tube(path,[.0036,.0032,.0027,.0022,.001],green[4],3)
            for j in range(5):
                ear = path[-3].lerp(path[-1],.11+j*.18)
                spread = ray(2.4*j)
                blade(m,ear,(spread*(.041-.007*j)+Z*.074+wind*.037)*size,
                      Z.cross(spread)*.007,rng.choice(straw),-Z*.017)


def bracken(m, rng):
    # Paired pinnae twist farther over as the frond opens. The longest
    # pinnae are near the base of the blade, tapering to one terminal tip.
    leaves = ("30_57_81_39", "30_83_100_46", "30_93_106_57", "30_67_88_47",
              "30_90_108_49", "30_81_95_43")
    bronze = ("30_110_82_42", "30_125_97_54", "30_110_105_51")
    for i in range(12):
        out = ray(i*2.4+.24*rng.random())
        side = Z.cross(out)
        root = out*rng.uniform(.028,.13)
        height = (.94-i*.052)*rng.uniform(.87,1.09)
        span = rng.uniform(.29,.48)+.025*i
        arc = rng.uniform(.46,.71)
        lean = rng.uniform(-.26,.26)
        def point(t):
            return (root+out*(span*t**2)+side*(lean*t**3)
                    +Z*(height*t*(1.46-arc*t*t)))
        m.tube([point(t) for t in (-.15,.22,.39,.53,.68,.82,.93,1.)],
               [.009,.008,.006,.005,.004,.003,.002,.001], "30_92_86_50",4)
        palette = bronze if i in (8,11) else leaves
        for j in range(22):
            t = .245+j*.033
            s = 1 if j%2 else -1
            scale = (.18-.116*t)*rng.uniform(.89,1.09)*(.65+.52*height)
            axis = side*s+out*(.39+.31*t)+Z*(.87-1.07*t)
            width = (out+Z*(.67-t))*(.19*scale)
            blade(m,point(t),axis*scale,width,rng.choice(palette),-Z*scale*.34)
        blade(m,point(.92),point(1.)-point(.87),side*.012,rng.choice(palette),-Z*.023)


def heather(m, rng):
    # Dark woody crowns, tawny tips and sparse clusters of faded bells.
    leaf = ("30_64_75_41", "30_89_94_53", "30_70_74_42", "30_102_95_50")
    flowers = ("31_132_90_102", "31_154_104_115", "31_123_81_99", "31_111_77_87")
    for i in range(24):
        out = ray(2.4*i)
        side = Z.cross(out)
        age = (i+.5)/24
        foot = out*(.17*age)
        knee = foot+out*(.17*age)+Z*.108
        shoot = (out*(.032+age*.147)+Z*(.47-age*.25))*rng.uniform(.69,1.08)
        m.tube([foot-Z*.119,knee,knee+shoot], [.011,.008,.002],"30_76_62_44",4)
        for j in range(12):
            axis = ray(2.41*j+i)
            base = knee+shoot*(j/14.)
            blade(m,base,(axis+Z*.94)*(.11-.005*j),Z.cross(axis)*.023,
                  rng.choice(leaf),Z*.027)
        if i%3==2:
            continue
        for j in range(7):
            base = knee+shoot*(.76+j*.036)
            unit = ray(j*2.4)
            blade(m,base,unit*.025+Z*.045,Z.cross(unit)*.012,rng.choice(flowers),-Z*.013)
        blade(m,knee+shoot*.94,shoot*.18,side*.009,rng.choice(leaf),-Z*.018)


def duff(m, rng):
    # Rain-darkened litter gathers around snapped twigs on the path edge.
    dry = ("30_92_69_42", "30_76_61_46", "30_114_83_51", "30_87_75_51", "30_69_54_33")
    for _ in range(5):
        foot = ray(0)*rng.uniform(-.66,.35)+ray(tau/4)*rng.uniform(-.24,.19)+Z*.007
        out = ray(rng.uniform(-1.1,1.1))
        turn = Z.cross(out)
        end = out*rng.uniform(.14,.36)
        knee = foot+end*.43+turn*.02+Z*.005
        m.tube([foot,knee,foot+end],[.011,.008,.004],"30_71_61_49",5,axis=Z)
        m.tube([knee,knee+end*.26+turn*.069-Z*.006],[.006,.002],dry[1],4,axis=Z)
        for i in range(16):
            axis = ray(rng.random()*tau)
            start = knee+ray(rng.random()*tau)*rng.uniform(.028,.16)-Z*rng.uniform(.002,.01)
            size = rng.uniform(.05,.11)
            width = .003 if i%3 else .29*size
            blade(m,start,axis*size,Z.cross(axis)*width,rng.choice(dry),Z*width*.54)


def roots(m, rng):
    # Buttresses that flatten out, split and disappear under the bank.
    bark = ("33_71_54_42", "33_63_54_47", "33_68_58_45")
    for i in range(7):
        out = ray(tau*i/7+rng.uniform(-.22,.22))
        side = Z.cross(out)
        size = rng.uniform(.73,1.19)
        height = rng.uniform(.32,.55)
        rings = []
        for j,(r,z,w,h) in enumerate(((.06,height,.08,.09),(.15,height*.66,.14,.16),
                                     (.28,.093,.15,.16),(.46,.028,.11,.087),
                                     (.61,.009,.076,.072),(.8,-.014,.065,.054),
                                     (.97,-.022,.039,.037),(1.13,-.14,.017,.019))):
            p = out*(r*size)+side*(.11*sin(7*r+i)*r)+Z*z
            rings.append([p+(side*(cos(a)*w)+Z*(sin(a)*h))*rng.uniform(.86,1.11)
                          for a in (k*tau/9 for k in range(9))])
            if j==4:
                fork = out*.14+side*rng.choice((-.18,.2))
                m.tube([p,p+fork,p+fork*1.53+out*.09-Z*.027,p+fork*2-Z*.12],
                       [.061,.044,.026,.011],rng.choice(bark),6,axis=Z)
        m.loft(rings,rng.choice(bark))


def sward(m, rng):
    # A low mat of cropped fescue between the taller clumps of moor grass.
    # Each tiller has a green centre and a skirt of dry, flattened blades.
    live = ("30_74_81_47", "30_92_96_51", "30_71_84_49", "30_106_102_61")
    dry = ("30_124_111_72", "30_95_88_55", "30_116_104_67")
    wind = ray(.39)
    for i in range(41):
        r = ((i+.5)/41)**.52
        a = 2.4*i+rng.uniform(-.29,.29)
        root = ray(0)*(1.13*cos(a)*r)+ray(tau/4)*(.61*sin(a)*r)
        size = rng.uniform(.19,.32)*(1-.5*r**3)
        for j in range(9):
            out = ray(2.4*j+a)
            age = (j+.45)/9
            p = root+out*(.12*age)-Z*.063
            h = size*rng.uniform(.67,1.18)
            bend = (wind*.47+out*age)*h
            wide = Z.cross(out)*rng.uniform(.008,.017)
            knee = p+Z*(.064+.51*h)+bend*.26
            tip = p+Z*(.068+h*(1-.81*age**3))+bend
            k = len(m.p)
            m.p.extend((p-wide,p+wide,knee+wide*.65,knee-wide*.65,tip))
            colour = rng.choice(dry if j>6 else live)
            m.face((k,k+1,k+2,k+3),colour)
            m.face((k+3,k+2,k+4),colour)


def myrtle(m, rng):
    # Sweet gale roots in wet soil. Woody shoots above a scoured base
    # carry small, blunt, alternating leaves and last year's catkins.
    wood = "33_75_58_45"
    greens = ("30_61_75_47", "30_72_87_48", "30_103_108_62", "30_83_99_63")
    bronze = ("30_121_98_56", "30_116_91_58", "30_98_79_54")
    for i in range(16):
        out = ray(i*2.4)
        side = Z.cross(out)
        age = i/16
        root = out*(.04+.18*age)
        reach = out*(.14+.55*age)
        rise = Z*(rng.uniform(.89,1.2)-.49*age)
        top = root+reach+rise
        knee = root+reach*.26+rise*.41
        m.tube([root-Z*.14,knee,top],[.019,.011,.002],wood,5)
        for j in range(3):
            base = knee.lerp(top,.27*j)
            aim = side*(.33 if j%2 else -.27)+reach*.31+Z*rng.uniform(.32,.5)
            end = top if j==2 else base+aim
            if j!=2:
                m.tube([base,end],[.008,.002],wood,4,axis=Z)
            for k in range(12):
                p = base.lerp(end,(k+.6)/12)
                axis = ray(i+2.43*k+.3*j)
                long = axis*rng.uniform(.061,.123)+Z*(.033+.004*k)
                shade = bronze if i in (7,12,15) else greens
                blade(m,p,long,Z.cross(axis)*.023,rng.choice(shade),-Z*.029)
            if i%3==1:
                m.tube([end-Z*.01,end+Z*.028,end+Z*.053],
                       [.007,.011,.004],"30_126_90_46",5)


def snag(m, rng):
    # Wind-split pine, the bark still clinging in long strips. Expose the
    # lighter heartwood in a torn rim and splinters at the break.
    bark = ("33_65_52_40", "33_73_61_47", "33_92_78_61", "33_79_65_51")
    wood = "33_142_118_82"
    n = 28
    rim = [rng.uniform(-.21,.12)+.53*max(0.,cos(tau*j/n))**4 for j in range(n)]
    rings = []
    for h,r,tear in ((-.27,.39,0.),(.04,.356,0.),(.31,.278,0.),(.88,.236,0.),
                     (1.24,.214,.44),(1.57,.198,1.),(1.59,.164,1.),(1.35,.084,.48)):
        ring = []
        for j in range(n):
            a = tau*j/n+.047*h
            flute = (.026+.065*max(0.,1-h*3))*cos(a*7)
            radius = r+flute+rng.uniform(-.009,.009)
            ring.append(ray(a)*radius+ray(0)*(.086*h*h)+Z*(h+tear*rim[j]))
        rings.append(ring)
    start = len(m.faces)
    m.loft(rings,wood)
    for j in range(n):
        colour = rng.choice(bark)
        if colour not in m.materials:
            m.materials.append(colour)
        for k in range(5):
            m.paint[start+k*n+j] = m.materials.index(colour)
    for j in (0,1,3,8,15,19,26):
        p = rings[5][j]
        m.tube([p-Z*.12,p+Z*.04,p+Z*rng.uniform(.11,.3)+ray(tau*j/n)*.049],
               [.031,.016,.003],wood,5)
    for i in range(7):
        out = ray(i*tau/7)
        m.tube([out*.19+Z*.57,out*.31+Z*.178,out*.53+Z*.012,out*.82-Z*.155],
               [.097,.117,.084,.032],rng.choice(bark),8,axis=Z.cross(out))
    # Bracket fungi grow horizontally on the sheltered side of the bole.
    for i in range(9):
        h = .37+i*.081
        out = ray(2.67+.39*sin(i*.92))
        side = Z.cross(out)
        centre = out*.202+ray(0)*(.086*h*h)+Z*h
        w = rng.uniform(.066,.174)
        shelf = []
        for radius,z in ((.56,-.19),(1.,0.),(.95,.061),(.69,.18),(.22,.25)):
            shelf.append([centre+w*(radius*(side*cos(a)+out*.79*sin(a))+Z*(z+.047*sin(a*4)))
                          for a in (j*tau/14 for j in range(14))])
        m.loft(shelf,"30_129_105_77" if i%3 else "30_103_82_52")


def nurse_log(m, rng):
    # A fallen pine lying along X. The softer centre has rotted away from
    # the torn end. Individual strands of bark run through the whole bend.
    along, across = ray(0), ray(tau/4)
    bark = ("33_64_55_46","33_80_66_53","33_73_59_44","33_58_52_47")
    wood = "33_125_98_67"
    n = 36
    grain = [rng.choice(bark) for _ in range(n)]
    flute = [rng.uniform(.89,1.09) for _ in range(n)]
    tear = [rng.uniform(-.14,.14)+.11*cos(j*.54) for j in range(n)]

    def core(x):
        return along*x+across*(.042*sin(2.3*x))+Z*(.114-.027*x+.034*cos(x*3.))

    def radius(x):
        return .178-.026*x

    rings = []
    for x,scale,fray in ((-.96,.24,0.),(-1.32,.57,.42),(-1.49,.77,1.),(-1.49,1.,1.),
                         (-1.06,1.,0.),(-.64,1.,0.),(-.27,1.,0.),(.18,1.,0.),(.57,1.,0.),
                         (.95,1.,0.),(1.36,1.,-.56),(1.36,.85,-.56),(1.32,.42,-.36)):
        ring = []
        for j in range(n):
            a = j*tau/n+x*.073
            r = scale*radius(x)*flute[j]*rng.uniform(.96,1.04)
            ring.append(core(x)+along*(fray*tear[j])+r*(across*cos(a)+Z*sin(a)))
        rings.append(ring)
    start = len(m.paint)
    m.loft(rings,wood)
    for k in range(10):
        for j in range(n):
            if k==2:
                continue
            colour = grain[j] if k>=3 else "33_48_38_30"
            if colour not in m.materials:
                m.materials.append(colour)
            m.paint[start+k*n+j] = m.materials.index(colour)
    for j in (1,3,6,17,19,32):
        p = rings[3][j]
        m.tube([p+along*.16,p,p-along*rng.uniform(.12,.32)],
               [.029,.021,.002],wood,5,axis=Z)
    for x,a in ((-.91,.39),(-.68,2.5),(.17,2.98),(.61,.89),(.94,.12)):
        out = across*cos(a)+Z*sin(a)
        p = core(x)+out*radius(x)
        end = p+out*rng.uniform(.14,.27)+along*.12
        m.tube([p-out*.096,p,p.lerp(end,.51),end],[.081,.069,.041,.024],
               rng.choice(bark),9,axis=along)
        m.tube([end,end+(end-p)*.08],[.023,.011],wood,7,axis=along)
    # Moss cushions catch rain along the upper ridge. Leave runs of exposed
    # bark between colonies and a small shelf of fungi in the lee.
    moss = ("30_66_78_39","30_77_84_47","30_86_96_50","30_60_69_42")
    for x0,a0 in ((-.88,1.24),(-.23,1.81),(.05,1.98),(.79,1.14)):
        for _ in range(21):
            x = x0+rng.uniform(-.31,.31)
            a = a0+rng.uniform(-.62,.62)
            out = across*cos(a)+Z*sin(a)
            side = out.cross(along)
            p = core(x)+out*radius(x)
            size = rng.uniform(.046,.093)
            pad = []
            for h,r in ((-.61,.57),(.07,1.),(.45,.69),(.58,.23)):
                pad.append([p+size*(out*h+r*(along*1.44*cos(t)+side*.76*sin(t)))
                            for t in (j*tau/8 for j in range(8))])
            m.loft(pad,rng.choice(moss))
    for i in range(8):
        x = -.56+.057*i
        p = core(x)-across*radius(x)+Z*(.041+.03*sin(2.*i))
        r = rng.uniform(.064,.128)
        m.loft([[p+r*(Z*z+w*(along*cos(t)+across*.81*sin(t)))
                 for t in (j*tau/13 for j in range(13))]
                for z,w in ((-.14,.61),(.0,1.),(.08,.95),(.21,.39))],
               "30_144_121_86" if i%2 else "30_98_75_48")


def foxglove(m, rng):
    # A second stem rises from a basal rosette. Older flowers hang below
    # the buds on one face of the stem, exposing the pale lower lips.
    greens = ("30_67_85_54","30_72_96_53","30_91_104_65","30_78_84_45")
    pinks = ("31_157_82_108","31_147_73_102","31_123_61_91","31_170_100_123")
    for i, size in enumerate((1.04,.71,.39)):
        root = ray(i*2.4)*(.21 if i else 0.)
        front = ray(i*1.37+.8)
        edge = Z.cross(front)
        def stem(t):
            return root+size*(Z*t+front*(.022*t+.093*t*t)-edge*.037*t)
        m.tube([stem(t) for t in (-.09,.24,.58,.84,1.05)],
               [.011,.01,.007,.004,.0015],greens[2],5)
        for j in range(21):
            t = .045+.51*(j/21.)**2
            v = ray(j*2.4+.76*i)
            span = (.29-.23*t)*rng.uniform(.72,1.1)*size**.48
            blade(m,stem(t),(.91*v+Z*(.61+t))*span,
                  Z.cross(v)*span*.205,rng.choice(greens),-Z*span*(.88-.69*t))
        if i==2:
            continue
        for j in range(17):
            t = .56+j*.029
            base = stem(t)
            v = ray(i*1.37+.8+(-1 if j%2 else 1)*rng.uniform(.19,1.03))
            side = Z.cross(v)
            length = size*(1.-.68*(j/17.)**4)
            angle = -.55+.81*(j/16.)**2
            # Flared corolla, faceted throat and a longer lower lip.
            throat = base+length*(.017*v+Z*.004)
            mouth = throat+length*(.039*v+Z*(.048*angle))
            m.tube([base,throat,mouth],[.002,.0075*length,.014*length],
                   rng.choice(pinks) if j<14 else greens[2],6,axis=side)
            if j<14:
                blade(m,mouth-Z*.011*length,(v*.015-Z*.004)*length,
                      side*.012*length,"31_202_159_157",-Z*.005*length)


def whin(m, rng):
    # Wind-clipped gorse. Ragged spines cover a knot of older bare wood.
    green = ("30_79_88_41","30_56_74_46","30_75_79_42","30_65_81_50")
    blossom = ("31_185_132_39","31_161_112_38","31_219_165_52")
    for i in range(27):
        v=ray(2.4*i)
        side=Z.cross(v)
        t=((i+.6)/27)**.63
        base=v*(t*.31)
        foot=base-Z*.145
        fork=base+v*.16+Z*(.23-.1*t)
        head=fork+Z*(.64-.29*t+rng.uniform(-.08,.11))+v*(.41*t)+ray(.3)*.17
        m.tube([foot,fork,head],[.022,.012,.003],"30_75_66_43",4)
        for j in range(6):
            u=fork.lerp(head,.21+.132*j)
            sprig=ray(i*2.4+j*2.41)
            end=u+Z*rng.uniform(.12,.22)+sprig*.14
            for k in range(4):
                tip=ray(i+j*2.41+k*2.4)
                p=u.lerp(end,k*.25)
                blade(m,p,(end-p)*.84+tip*.076+Z*.047,Z.cross(tip)*.039,
                      rng.choice(green),tip*.042)
            if i%4==0 and j>=3:
                for k in range(3):
                    blade(m,end+side*(k-1)*.025,sprig*.026+Z*.037,
                          Z.cross(sprig)*.018,rng.choice(blossom),-Z*.012)


def build():
    result = {}
    for name, grow in (("ValeBent",bent), ("ValeBracken",bracken), ("ValeHeather",heather),
                       ("ValeDuff",duff), ("ValeRoots",roots), ("ValeSward",sward),
                       ("ValeBogMyrtle",myrtle), ("ValeSnag",snag),
                       ("ValeNurseLog",nurse_log), ("ValeFoxglove",foxglove),
                       ("ValeWhin",whin)):
        m = Carving()
        grow(m,Random(65943))
        result[name] = [m.finish(name)]
    return result
