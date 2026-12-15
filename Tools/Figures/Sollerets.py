"""Greaves, goussets, plate sleeves, articulated gauntlets and sabatons.
Section stations are in mm, with the medial side mirrored about the sagittal plane.
"""
from math import sin,cos,exp,pi
import Characters as c
from Characters import V,np
from Atelier import steel,edge,iron,brass,leather,mail,cloth,oxblood


def _blend(stations,n):
    p=np.array(stations,float)
    q=np.gradient(p,axis=0)
    k=np.arange((len(p)-1)*n)
    u=(k%n/n)[:,None]
    a=k//n
    v=1-u
    s=v*v*((1+2*u)*p[a]+u*q[a])+u*u*((1+2*v)*p[a+1]-v*q[a+1])
    return np.vstack((s,p[-1]))


def _plate(name,rows,m,depth=1.75,closed=True):
    o=c.grid(name,rows,m,sub=0,closed=closed)
    if depth>0:
        thick=o.modifiers.new('Backing','SOLIDIFY')
        thick.thickness=depth*.001;thick.offset=-1
        bevel=o.modifiers.new('Eased iron','BEVEL')
        bevel.width=min(.0008,depth*.0004);bevel.segments=2
        bevel.angle_limit=.78
        bevel.harden_normals=True
    return o


def _wire(name,row,r,m=edge,loop=False):
    pts=list(row)
    if loop:pts+=pts[:2]
    c.lines(name,[pts],r*.001,m)


class _Limbs:
    def __init__(self,s):
        self.s=s
        self.studs=[]
        self.stride=57*s

    def _band(self,name,stations,m=steel,flutes=0,ridge=0,trim=0,sweep=0,arc=pi,
              stud=False,n=84,wall=1.85,rough=0):
        """Bottom up, five values per station (height, east, south, half breadth, half depth)."""
        s=self.s;rows=[]
        samples=_blend(stations,5)
        full=arc>=pi
        theta=np.linspace(-arc,arc,n,endpoint=not full)
        for j,(z,x,y,w,d) in enumerate(samples):
            t=j/(len(samples)-1)
            row=[]
            for a in theta:
                front=max(0,cos(a))
                apex=exp(-abs(a)*10)
                # Slight fan to the channels of the fluted plates.
                ribs=(.50+.50*cos(a*(18-3.8*t)))**2.75
                side=(1-exp(-75*a*a))*exp(-abs(a)**3)
                radius=flutes*(ribs-.25)*side*sin(pi*t)**.7+ridge*apex
                radius+=rough*(sin(13*a+.095*z+sin(4*a))+.44*sin(42*t+3*a)+.29*sin(10*a+29*t))
                fall=sweep*(front**4-.08)*(.72+.28*cos(2*pi*t))
                row.append((s*(x+(w+radius)*sin(a))*.001,(y-(d+radius)*cos(a))*.001,(z+fall)*.001))
            if s<0:row.reverse()
            rows.append(row)
        _plate(name,rows,m,wall,full)
        if trim:
            for i in (0,-1):_wire(name+' | rolled margin',rows[i],trim,edge,full)
        if stud:
            for j in (len(rows)//4,3*len(rows)//4):
                for a in (-1,1):
                    self.studs.append((rows[j][round((.5+s*a*.96/(2*arc))*n)],3.15))
        return rows

    def _wing(self,title,p,r,tilt):
        """Dished side fans at elbow and knee, softly scalloped around the pivot."""
        s=self.s;x,y,z=p
        rows=[]
        for t in np.linspace(.01,1,15):
            row=[]
            for a in np.arange(88)*2*pi/88:
                h=r*t*(.96+.16*cos(2*a)+.045*cos(6*a))
                v=h*sin(a);u=h*cos(a)
                bulge=22*(1-t**1.6)+2.5*sin(pi*t)*cos(8*a)
                row.append((s*(x+bulge-14*abs(cos(a))*t-6*t*t)*.001,
                            (y+.84*u+tilt*v)*.001,(z+1.16*v)*.001))
            if s<0:row.reverse()
            rows.append(row)
        _plate(title,rows[::-1],steel)
        _wire('Fan | rim',rows[-1],1.8,edge,True)
        _wire('Fan | rubbed line',rows[-3],.82,iron,True)
        self.studs.append(((s*(x+22)*.001,y*.001,z*.001),5.6))

    def _shoe(self):
        s=self.s;sy=self.stride
        # Local shoe coordinates, measured forward from the ankle. The left
        # foot turns slightly farther out and takes more weight.
        rot=.171+.064*s
        def xyz(x,l,z):
            return (s*(161+cos(rot)*x+sin(rot)*l)*.001,(sy+sin(rot)*x-cos(rot)*l)*.001,z*.001)
        keys=[(-81,2,18,3),(-70,33,52,2),(-47,49,103,1),(0,53,139,0),
              (49,57,115,0),(88,61,84,0),(135,66,65,0),(166,59,57,2),
              (212,45,52,4),(240,30,49,6),(257,16,46,7),(262,1,40,8)]
        profile=_blend(keys,14)
        def form(l):
            return [np.interp(l,profile[:,0],profile[:,i]) for i in (1,2,3)]
        def section(l,t,layer=0):
            w,h,b=form(l)
            x=w*sin(t)
            lift=max(0,cos(t))**.69
            return xyz(x+sin(t)*layer,l,b+14+max(1,h-b-14)*lift+layer*lift)
        tread=[[xyz(s*t*(w+1.8),l,b) for t in (-1.,-.8,0.,.8,1.)] for l,w,h,b in profile]
        _plate('Outsole | tread',tread,iron,4,False)
        for name,m,low,high in [('Outsole',iron,0,8),('Welt',leather,7,15)]:
            loops=[]
            for t in np.linspace(low,high,3):
                row=[xyz((w+1.8),l,b+t) for l,w,h,b in profile]
                row.extend(xyz(-(w+1.8),l,b+t) for l,w,h,b in reversed(profile))
                if s>0:row.reverse()
                loops.append(row)
            _plate(name,loops,m,2.4)
            _wire('Stitched welt',loops[-1],1.26,m,True)
        foot=[]
        for l,w,h,b in profile:
            row=[section(l,a) for a in np.linspace(-pi/2,pi/2,43)]
            if s<0:row.reverse()
            foot.append(row)
        _plate('Leather shoe',foot[::-1],leather,1.2,False)
        for j,(a0,a1) in enumerate([(-87,-8),(-20,50),(34,74),(62,99),(86,124),(111,149),(137,174),(161,200),(185,262)]):
            rows=[]
            for t in np.linspace(0,1,19):
                row=[]
                for a in np.linspace(-pi/2,pi/2,53):
                    l=a0+(a1-a0)*t
                    l+=min(1,max(0,(255-l)/36))*(8*cos(a)**4-4)
                    h=3.9+4.4*t+2.1*exp(-abs(a)*7)+.68*sin(4*a)
                    xyz1=section(l,a,h)
                    if j==8 and t>.93:
                        u=max(0,(t-.944)/.056)
                        end=xyz(14*sin(a),266-3*abs(sin(a)),21)
                        xyz1=tuple(x*(1-u)+y*u for x,y in zip(xyz1,end))
                    row.append(xyz1)
                if s<0:row.reverse()
                rows.append(row)
            _plate('Sabatons | toe' if j==8 else 'Sabatons | lame',rows[::-1],steel,1.9,False)
            _wire('Instep roll',rows[-1],1.23)
            if j>=2:
                for k in (5,-6):self.studs.append((rows[8][k],2.15))

    def _leg(self):
        s=self.s;sy=self.stride*.92
        knee=self.stride*.6-27
        self._shoe()
        self._band('Boot neck',[(58,161,sy,44,46),(120,161,sy,46,50),(195,158,sy,36,37)],leather,rough=1)
        self._band('Joint padding',[(143,161,sy,33,32),(293,154,sy,34,36),
            (418,148,sy*.7+9,38,39),(490,141,knee,56,55),(530,141,knee,61,62),(748,124,knee*.52,73,72),(940,109,0,83,87)],mail,rough=1)
        greave=[(114,161,sy,61,72),(133,160,sy,58,67),
                 (181,159,sy,48,58),(241,157,sy,48,60),(323,152,sy*.93,63,72),
                 (389,148,sy*.74+9,69,79),(430,145,knee*.78+25,67,76),(494,141,knee+8,65,69)]
        self._band('Greave',greave,
                 flutes=4.4,ridge=7,trim=1.92,sweep=8,stud=True,n=116)
        self._band('Ankle | articulated cuff',[(90,162,sy,61,69),(102,161,sy,63,74),(130,160,sy,60,72)],
                   m=iron,ridge=4,trim=1.55,sweep=16)
        shaft=_blend(greave,5)
        strap=[]
        for z in (391,399,407):
            x,y,w,d=[np.interp(z,shaft[:,0],col) for col in shaft.T[1:]]
            strap.append((z,x,y,w+3.5,d+4))
        self._band('Backstrap',strap,m=leather,ridge=6,flutes=2,stud=False)
        self._band('Cuisses',[(558,138,knee,72,75),(631,134,knee*.82,79,86),
                (714,124,knee*.56,88,94),(794,119,knee*.31,95,103),(881,113,0,94,104)],
                flutes=5.4,ridge=4,trim=2.3,sweep=-16,stud=True,n=116)
        for i in (-2,-1,1,2):
            x=141-2*i;y=knee+abs(i)*3;z=531+27*i;r=78+2*i
            self._band('Poleyn | suspension',[(z-20,x,y,r+3,r+10),(z+8,x,y,r+2,r+10),(z+21,x,y,r,r+7)],
                       ridge=3,trim=1.3,sweep=-10,arc=1.92,n=58)
        self._band('Poleyn | knee',[(481,143,knee,74,88),(498,142,knee,80,96),
            (535,141,knee,84,105),(560,140,knee,80,97),(583,138,knee,78,92)],
            flutes=2,ridge=5,trim=1.94,sweep=-12,arc=1.99,stud=True)
        self._wing('Poleyn | fan',(221,knee-6,536),69,-.16)


    def _hand(self):
        s=self.s
        # The gauntlet hangs from the wrist. Lay the thumb onto the first two
        # fingers with a slight inward curl rather than an open mannequin hand.
        q=-151+s*18
        self._band('Gauntlet | palm',[(825,317,q-27,22,38),(850,319,q-24,33,53),
             (893,320,q-13,34,51),(961,320,q+10,30,39)],leather,rough=.9)
        cuff=self._band('Gauntlet | cuff',[(903,320,q-10,44,50),(931,320,q+4,43,47),
             (973,323,q+28,52,56),(997,324,q+39,65,65)],flutes=4,ridge=3,trim=2.2,sweep=8,stud=True)
        _wire('Cuff | chasing',cuff[-3],.91,iron,True)
        _wire('Cuff | latten',cuff[-2],.63,brass,True)
        for j in range(4):
            z=844+20*j
            w=45-1.7*j
            d=61-j*2.6
            self._band('Gauntlet | metacarpal',[(z-8,322,q-22+j*5,w,d),(z+5,322,q-19+j*5,w+1,d+2),(z+19,321,q-15+j*5,w-3,d)],
                flutes=2,trim=1.25,sweep=-3,arc=2.35,n=54)
        for i in range(4):
            length=[74,83,78,66][i]
            y=q-56+i*22.5
            z=851-3.2*i
            points=[(344,y,z+7,12.3),(344,y-4,z-length*.33,12.5),(336,y-5,z-length*.62,11),
                    (316,y-3,z-length*.78,10.3),(305,y+1,z-length*.74,7.5),(302,y+1,z-length*.73,2)]
            self._finger(points)
        self._finger([(328,q-48,900,16),(313,q-69,881,15.5),(298,q-75,861,14.7),
                        (290,q-69,839,13.1),(288,q-55,828,9.5),(288,q-48,825,4)],True)

    def _finger(self,points,thumb=False):
        s=self.s
        spine=_blend(points,9)
        def section(i,t,r):
            p=spine[i];a=V(spine[max(i-1,0)][:3])-V(spine[min(i+1,len(spine)-1)][:3])
            axis=a.normalized()
            guide=V((1,-1,.1)) if thumb else V((1,0,-.16))
            v=axis.cross(guide).normalized()
            u=v.cross(axis).normalized()
            x,y,z=V(p[:3])+(cos(t)*u+sin(t)*v)*(r+p[3])
            return (s*x*.001,y*.001,z*.001)
        def band(i0,i1,arc,m,name,trim):
            rows=[]
            for i in range(i0,i1):
                u=(i-i0)/(i1-i0)
                r=(1.7+1.32*sin(pi*u)+.78*u) if trim else 0
                row=[section(i,t,r) for t in np.linspace(-arc,arc,21,endpoint=trim)]
                if s<0:row.reverse()
                rows.append(row)
            _plate(name,rows[::-1],m,.96 if trim else 0,not trim)
            if trim:_wire('Gadling rim',rows[-1],.77,edge)
        band(0,len(spine),pi,leather,'Liner',False)
        for j,(a,b) in enumerate(((0,10),(9,19),(18,28),(27,40))):
            band(a,b,1.96,steel if j!=1 else iron,'Finger | lame',True)
        self.studs.append((section(6,0,3.9),1.83))

    def _arm(self):
        s=self.s;q=-151+s*18
        self._band('Padded arm',[(906,320,q-9,24,28),(1003,324,q+47,31,33),
              (1100,324,q+90,43,41),(1182,305,-18,49,50),(1271,282,-10,52,55),
              (1393,250,0,70,74),(1492,222,0,71,75)],mail,rough=1)
        self._band('Rerebrace',[(1200,298,-16,65,69),(1281,279,-9,70,73),
              (1363,255,0,75,79),(1398,247,0,74,77)],flutes=4.5,ridge=2,trim=1.65,stud=True)
        self._band('Rerebrace | turning collar',[(1261,284,-10,74,76),(1270,282,-10,76,78),(1282,278,-9,74,77)],
                    m=iron,trim=1.29)
        self._band('Vambrace',[(962,321,q+20,36,36),(1016,324,q+45,47,52),
                    (1087,322,q+87,59,61),(1134,314,-39,62,60),(1159,307,-28,60,61)],
                    flutes=4.2,ridge=3.5,trim=1.62,stud=True,sweep=13)
        for i in (-1,1):
            x=305-i*11;y=-25+12*i;z=1178+i*40
            self._band('Couter | slide',[(z-20,x,y,69,81),(z+10,x,y,70,79),(z+24,x,y,68,76)],
                    m=iron,trim=1.4,sweep=5)
        self._band('Couter',[(1136,314,-36,74,87),(1162,312,-26,80,89),(1180,305,-18,80,91),
                    (1202,296,-13,78,88),(1219,292,-9,74,85)],ridge=1.2,trim=1.66,sweep=3,stud=True)
        self._wing('Couter | fan',(378,-18,1180),58,.55)
        self._hand()

    def _rivet_heads(self):
        # Batch individual forged domes into one object for each side.
        verts=[];faces=[]
        for p,radius in self.studs:
            x,y,z=p;rr=radius*.001
            lo=len(verts)
            for j in range(9):
                phi=pi*((j+.02)/8.04-.5)
                for i in range(14):
                    t=i*pi/7
                    verts.append((x+rr*cos(t)*cos(phi),y+rr*sin(t)*cos(phi),z+rr*sin(phi)))
                    if j:
                        k=lo+j*14+i;l=lo+j*14+(i+1)%14
                        faces.append((k-14,l-14,l,k))
            faces.append(tuple(reversed(range(lo,lo+14))))
            faces.append(tuple(range(lo+112,lo+126)))
        c.mesh('Latten | rivet heads',verts,faces,brass)


def limbs():
    for side in (-1,1):
        m=_Limbs(side)
        m._leg()
        m._arm()
        m._rivet_heads()

