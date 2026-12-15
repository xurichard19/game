"""The ash cantor's vesture. All cuts and physical coordinates are in metres."""
import numpy as np
from numpy import sin, cos, exp, pi
import Characters as c
from Atelier import purple, plum, brocade, brass, leather, iron


def _bell(x, width):
    return exp(-(x/width)**2)


def _fade(x):
    x=np.clip(x,0.,1.)
    return x*x*(3.-2.*x)


def _curl(p):
    return .76*sin(p)-.25*cos(2*p+.6)-.148*sin(3*p+.68)+.055*cos(4*p+.124)


def _profile(t, keys):
    # Non-uniform cubic interpolation through the cutting stations.
    k=np.array(keys)
    u,v=k[:,0],k[:,1:]
    m=np.gradient(v,u,axis=0)
    i=np.clip(np.searchsorted(u,t)-1,0,len(k)-2)
    dt=(u[i+1]-u[i])[...,None]
    b=(t[...,None]-u[i,None])/dt
    a=1.-b
    p=a*a*((1+2*b)*v[i]+b*dt*m[i])+b*b*((1+2*a)*v[i+1]-a*dt*m[i+1])
    return np.moveaxis(p,-1,0)


def _piece(name, data, mat, loop=True, gauge=.0023, sub=1):
    d=np.asarray(data)
    o=c.grid(name,d.tolist(),mat,closed=loop,sub=sub)
    uv=o.data.uv_layers.new(name='Warp and weft')
    n=d.shape[1]
    spans=n if loop else n-1
    i=np.arange((d.shape[0]-1)*spans)
    x,y=i%spans,i//spans
    uv.data.foreach_set('uv',np.array((x/spans,y/(len(d)-1),(x+1)/spans,y/(len(d)-1),
                           (x+1)/spans,(y+1)/(len(d)-1),x/spans,(y+1)/(len(d)-1)),np.float32).T.copy().ravel())
    if gauge:
        m=o.modifiers.new('Folded facing','SOLIDIFY')
        m.thickness=gauge
        m.offset=-1.
    return o


def _points(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),axis=-1)


def _selvedge(name, path, radius, material, closed=False):
    a=path.tolist()
    if closed:a+=a[:2]
    return c.lines(name,[a],radius,material)


def _fray(edge,material,seed,amount=.014):
    rng=np.random.default_rng(seed)
    pieces=[]
    for i in range(len(edge)-1):
        if rng.random()<.20:continue
        for j in range(rng.integers(1,5)):
            x,y,z=edge[i]+(edge[i+1]-edge[i])*rng.random()
            w=rng.uniform(.24,.67)
            h=amount*rng.uniform(.17,1.6)*(.64+.39*sin(i*.19))
            pieces.append([(x,y,z+.001,w),(x+rng.uniform(-.001,.001),y-.001,z-.43*h,w),
                (x+rng.uniform(-.003,.003),y-.002,z-h,.08)])
    c.lines('Worn threads',pieces,.00077,material)


def _hem(a):
    return .007+.0031*sin(19*a+sin(7*a))+.0029*sin(32*a+2.3)+.0017*sin(53*a)


def _skirt(a,t):
    w,d,x0,y0=_profile(t,[(0,.383,.415,-.021,.153),(.026,.342,.341,-.015,.115),
        (.086,.288,.251,-.008,.052),(.23,.236,.214,.014,.027),(.53,.189,.168,.011,.009),
        (.81,.154,.131,0.,.006),(.94,.139,.107,-.004,-.003),(1,.125,.099,0.,0.)])
    floor=_bell(t,.087)
    p=a+.047*sin(7*a-1.14*t)+.018*sin(12*a+2*t)+.11*(1.-t)*cos(2*a+2*t)+.19*(1.-t)**2
    rim=(.014+.027*floor)*_curl(21*p+1.2*sin(6*p+1.6*t))
    rim+=.008*_curl(34*p+2.1*sin(9*a+1.6*t))+.009*sin(9*p-6*t)
    rim+=.011*floor*sin(115*t+6*sin(3*a))
    rim+=.012*_bell(t-.89,.092)*_curl(61*t+2*sin(6*a)+4*a)
    rim*=1.-_fade((t-.945)*19)
    front=_bell(a+.325,.38)*_bell(t-.463,.19)
    return _points(x0+(w+rim)*sin(a),y0-(d+rim)*cos(a)-.065*front,
                  .001+t*1.057+_hem(a)*floor)


def _robe():
    a=np.linspace(-pi,pi,360,endpoint=False)[None,:]
    t=np.linspace(0,1,126)[:,None]
    _piece('Undergown | gathered wool',_skirt(a,t),purple)
    # The outer robe falls open, revealing the fine gathers beneath.
    u=np.linspace(0,1,350)[None,:]
    gap=.21+.58*(1-t)**2+.067*cos(7*t)
    a=gap+(2*pi-2*gap)*u
    a=a+.041*sin(6*t)+.09*sin(3*t)
    lower=.012+.019*sin(7*a)+.011*cos(14*a)+.016*sin(23*a)+.009*cos(49*a+2)
    height=_fade(cos(a))*(.055+lower)+.02*(1.-cos(a))
    v=t+(1-t)*height
    p=_skirt(a,v)
    for _ in range(16):p[:,1:-1]=.23*p[:,:-2]+.54*p[:,1:-1]+.23*p[:,2:]
    hem=_bell(t,.10)
    phase=15*a-4*t+sin(4*a+4*t)+1.6*sin(8*a+2*t)
    drape=.047+.017*_curl(phase)+.013*_curl(25*a+3*t+2*sin(3*a))
    drape+=.013*_curl(12*t+7*a)+.035*hem*(1+.8*sin(7*a))
    drape*=1.-.86*_fade((t-.88)*9)
    p[...,0]+=sin(a)*drape
    p[...,1]-=cos(a)*drape
    p[...,1]+=.36*hem*_fade(-cos(a))
    p[...,2]+=.012*sin(6*a-2*t)*(1.-t)
    p[...,2]-=.055*hem*_fade(-cos(a))
    p[...,2]=np.maximum(.002,p[...,2])
    _piece('Outer robe | swept train',p,plum,False)
    _fray(p[0],plum,27,.023)
    for side in (1,-1):
        # A hand-laid doubled border, with a line of small interlocking lozenges.
        edge=p[:,::side][:,:11].copy()
        az=a[:,::side][:,:11]
        edge[...,0]+=.0026*sin(az)
        edge[...,1]-=.0026*cos(az)
        _piece('Orphrey | faded silk',edge[:,::side],brocade,False,.0012)
        for i in [0,-1]:
            _selvedge('Twisted selvage',edge[:,i],.00185,leather)
        for i in [1,-2]:
            _selvedge('Worn couching',edge[:,i],.00076,brass)
        lace=[]
        for j in range(4,len(edge)-7,6):
            u=edge[j:j+7].copy()
            u[...,1]-=.001
            for g in (1,-1):
                lace.append([u[k,5+g*int(3*sin(pi*k/6))].tolist() for k in range(7)])
        c.lines('Plaited trim',lace,.00068,brass)


def _chest():
    a=np.linspace(-pi,pi,256,endpoint=False)[None,:]
    t=np.linspace(0.,1.,95)[:,None]
    w,d,y0=_profile(t,[(0,.12,.094,0),(.136,.142,.112,-.013),(.31,.134,.11,-.011),
                      (.57,.157,.119,-.009),(.753,.194,.124,-.003),(.88,.219,.104,.004),
                      (.933,.203,.102,-.002),(1.,.072,.066,-.064)])
    p=20*a+2*sin(4*a+3*t)+1.74*cos(5*a-2*t)
    f=.009*_curl(p)+.005*_curl(37*a+3.4*t)
    f+=.015*_bell(t-.178,.167)*_curl(48*t+2.6*sin(3*a+3*t)+6*a)+.005*sin(6*a+t)
    f*=_fade(t*10)*_fade((1.-t)*17)
    f*=_fade((t-.103)*10)
    x=(w+f)*sin(a)
    y=y0-(d+f)*cos(a)-.012*_bell(a,.75)*_bell(t-.6,.35)
    z=1.017+.558*t+.012*sin(4*a+t)*sin(pi*t)
    _piece('Doublet | sunken ribcage',_points(x,y,z),purple)
    t=np.linspace(0.,1.,32)[:,None]
    r=.006*cos(19*t+sin(a*4)+4*a)*sin(pi*t)
    p=_points((.146+r)*sin(a),(.112+r)*-cos(a)-.006,1.011+.073*t+.011*sin(2*a)+.004*cos(5*a+t))
    _piece('Sash | folds',p,plum)
    p=_points((.152+.004*sin(pi*t))*sin(a),-(.130+.003*sin(pi*t))*cos(a)-.005,
              1.026+.036*t+.016*sin(2*a+.7)-.009*cos(a))
    _piece('Narrow girdle',p,leather)
    for i in [1,-2]:_selvedge('Sewn edging',p[i],.00109,brocade,True)


def _sleeve(s):
    # The sleeve narrows at the shoulder, then turns over the bent forearm.
    shoulder=np.array((s*.19,.014,1.51))
    elbow=np.array((s*.285,0,1.165))
    wrist=np.array((-.26,-.308,1.269) if s<0 else (.32,-.16,.925))
    points=[(0,*(shoulder+[-s*.08,0,-.034]),.026),(.1,*shoulder,.066),(.29,*(.5*shoulder+.5*elbow),.076),
        (.49,*(.1*shoulder+.9*elbow),.081),(.58,*(.91*elbow+.09*wrist),.089),
        (.75,*(.56*elbow+.44*wrist),.084),(1.,*(.215*elbow+.785*wrist),.071)]
    t=np.linspace(0.,1.,104)[:,None]
    a=np.linspace(0,2*pi,176,endpoint=False)[None,:]
    x,y,z,r=_profile(t,points)
    C=_points(x,y,z)
    T=np.gradient(C,axis=0)
    T/=np.linalg.norm(T,axis=2,keepdims=True)
    U=np.zeros_like(C)
    U[0]=np.array([0,-1,0])
    for i in range(1,len(U)):
        u=U[i-1]
        u=u-(T[i]*u).sum()*T[i]
        U[i]=u/np.linalg.norm(u)
    V=np.cross(T,U)
    N=U*cos(a[...,None])+V*sin(a[...,None])
    f=.0075*_curl(11*a+1.75*sin(3*a+4*t)+2*t)
    f+=.006*cos(18*a+2.5*sin(8*a-t*4))
    f+=.0135*_bell(t-.493,.21)*_curl(54*t+3*sin(a*3+t*11)+1.5*sin(7*a))
    rad=r+f+.01*sin(5*a+t)
    p=C+N*rad[...,None]
    # The lower arc turns down from the forearm into an elongated point.
    # Keeping this on the same cut preserves the trim around the opening.
    down=-N[...,2]/np.maximum(.12,np.sqrt(np.maximum(0.,1.-T[...,2]**2)))
    d=np.maximum((.50+.5*down),0.)
    weight=_fade((t-.29)/.46)*(.10+.9*_fade((t-.52)/.48))
    hem=weight*d**3.25
    fall=(.555 if s<0 else .47)+.048*cos(a+.45)+.023*sin(5*a)+.014*sin(13*a)+.005*cos(33*a)
    p[...,2]-=hem*fall
    p[...,0]+=s*(.016*sin(pi*hem)-.021*hem)+.008*sin(13*a-3.7*t)*hem
    p[...,1]+=.123*hem+.014*sin(16*a+2.1*t)*d*weight
    _piece('Pointed bell sleeve',p,purple)
    _piece('Turned cuff',p[-11:]+N[-11:]*.003,brocade)
    for i in (-10,-3):_selvedge('Cuff piping',p[i]+N[i]*.0038,.00131,brass,True)
    _fray(p[-1][d[-1]>.84],plum,43+s,.014)


def _mantle():
    # Hunched shoulders and pointed frontal cape, its hem lifted above the clasp.
    a=np.linspace(-pi,pi,320,endpoint=False)[None,:]
    t=np.linspace(0.,1.,72)[:,None]
    w,d,y0,z0=_profile(t,[(0.,.321,.187,.004,1.315),(.28,.311,.172,0,1.391),
        (.56,.286,.152,-.005,1.468),(.74,.232,.144,-.019,1.52),(.88,.154,.124,-.041,1.554),
        (1.,.073,.077,-.064,1.576)])
    p=16*a+1.68*sin(3*a+3*t)+.64*cos(9*a+t*1.6)
    s=.012*_curl(p)+.005*sin(33*a+t)+.004*cos(4*a+t*20)
    s*=(1.-t)**.75
    scallop=.0135*sin(9*a+1.2)+.005*sin(24*a)+.003*sin(46*a)
    z=z0+(1-t)**2.4*(scallop-.14*_bell(a,.389)-.068*cos(a*2)+.026*sin(3*a))
    z+=.087*sin(a)**2*sin(pi*t)-.021*sin(t*5)*cos(a)
    z-=.063*_fade(-cos(a))*(1.-t)**2
    X=(w+s)*sin(a)
    Y=y0-(d+s)*cos(a)
    p=_points(X,Y,z)
    _piece('Scalloped mantle',p,plum)
    _fray(p[0],plum,746,.017)
    _selvedge('Mantle border',p[1],.0026,brocade,True)
    for row in (4,6):
        _selvedge('Stitch',p[row],.00065,brass,True)
    # The cowl is cut from the mantle surface. Follow its changing slope
    # over each shoulder so the outer cloth stays clear of the lining.
    t=np.linspace(0.,1.,64)[:,None]
    start=.29+.063*sin(2*a-.64)+.073*cos(3*a)*sin(a)
    v=(start+(1.-start)*t)*(len(p)-1)
    i=np.clip(v.astype(int),0,len(p)-2)
    j=np.arange(p.shape[1])[None,:]
    u=(v-i)[...,None]
    q=p[i,j]*(1.-u)+p[i+1,j]*u
    phase=t+.044*sin(4*a+t*3)+.084*cos(2*a+.7)
    drape=.007*_curl(4*pi*phase)+.006*sin(7*pi*phase+7*a)
    clear=(.025+drape)*(.86+.52*cos(a)**2)*(1.-.89*t**4)
    q[...,0]+=sin(a)*clear
    q[...,1]-=cos(a)*clear
    q[...,2]+=.012+.009*sin(8*a+7*t)*(1.-t)+.006*sin(t*pi*7+4*a)
    _piece('Falling cowl',q,purple)
    _selvedge('Cowl welt',q[0],.002,brocade,True)
    # A cracked, narrow band of couched thread, following the gathered cloth.
    normal=np.cross(np.roll(q,-1,axis=1)-np.roll(q,1,axis=1),np.gradient(q,axis=0))
    normal/=np.maximum(1e-8,np.linalg.norm(normal,axis=2,keepdims=True))
    band=q+normal*.0012
    _piece('Mantle | worn braid',band[1:9],brocade,gauge=.00082)
    for i in (2,7):
        _selvedge('Mantle | thread',band[i]+normal[i]*.00031,.00068,brass,True)
    pieces=[]
    for j in range(0,320,4):
        for k in (1,-1):
            pieces.append([band[4+k*i,x%320]+.00042*normal[4+k*i,x%320]
                           for i,x in zip((0,2,0),(j,j+2,j+4))])
    c.lines('Mantle | interlace',pieces,.00054,brass)


def _chain():
    links=[]
    for height in (.117,.158):
        a=np.linspace(.0,1.,220)
        k=pi*a
        path=_points(-.124+.253*a,-.096-.101*sin(k)**.69,1.039-height*sin(k)+.018*a)
        length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=-1))]
        stations=np.linspace(0.,length[-1],round(length[-1]/.0095)+1)
        loop=np.stack([np.interp(stations,length,v) for v in path.T],axis=-1)
        for i,(centre,axis) in enumerate(zip(loop,np.gradient(loop,axis=0))):
            axis/=np.linalg.norm(axis)
            u=np.cross(axis,[0,1,0])
            u/=np.linalg.norm(u)
            if i%2:u=np.cross(axis,u)
            links.append([(centre+.0063*axis*cos(t)+.0034*u*sin(t)).tolist() for t in np.linspace(0,2*pi,16)])
    c.lines('Chain of office',links,.00116,brass)
    c.ball('Cabochon setting',(0.,-.136,1.044),(.036,.013,.04),brass)
    c.ball('Hollow boss',(0.,-.147,1.044),(.031,.007,.034),iron)
    for w,h in [(.023,.027),(.029,.033)]:
        _selvedge('Boss inlay',_points(w*sin(np.linspace(0,2*pi,48)),-.153,1.044+h*cos(np.linspace(0,2*pi,48))),.0014,brass)
    paths=[]
    for i in range(8):
        a=i*pi/4
        paths.append([(.021*sin(a),-.154,1.044+.024*cos(a),.36),(.008*sin(a+.11),-.155,1.044+.008*cos(a+.11),1.1),(0,-.158,1.044,.34)])
    c.lines('Fluted star',paths,.00245,brass)


def vesture():
    _robe()
    _chest()
    for s in (-1,1):_sleeve(s)
    _mantle()
    _chain()

