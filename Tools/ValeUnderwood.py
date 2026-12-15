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


def build():
    result = {}
    for name, grow in (("ValeBent",bent), ("ValeBracken",bracken), ("ValeHeather",heather),
                       ("ValeDuff",duff), ("ValeRoots",roots)):
        m = Carving()
        grow(m,Random(65943))
        result[name] = [m.finish(name)]
    return result
