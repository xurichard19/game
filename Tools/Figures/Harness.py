"""Plate harness for the walker. Modelled from independent, curved lames in metres."""
import Characters as c
from math import pi, sin, cos, exp
from mathutils import Vector as V
from Atelier import steel,edge,iron,brass,leather,mail

TAU=2*pi
def _curve(t, stations):
    # Cubic interpolation of irregularly spaced cross sections.
    j=0
    while j+2 < len(stations) and stations[j+1][0]<t:j+=1
    prev,p,q,nxt=stations[max(0,j-1)],stations[j],stations[j+1],stations[min(len(stations)-1,j+2)]
    dt=q[0]-p[0];u=c.clip((t-p[0])/dt)
    a=(1-u)**2;b=u*u
    return tuple(a*((1+2*u)*p[k]+dt*u*(q[k]-prev[k])/(q[0]-prev[0]))+
                 b*((3-2*u)*q[k]-dt*(1-u)*(nxt[k]-p[k])/(nxt[0]-p[0]))
                 for k in range(1,len(p)))

def _surface(label,fn,mat,steps,rows,closed=True,thick=.003):
    ans=[[fn(i/steps,j/rows) for i in range(steps+(not closed))] for j in range(rows+1)]
    ob=c.grid(label,ans,mat,sub=0,closed=closed)
    wall=ob.modifiers.new('Turned return','SOLIDIFY')
    wall.thickness=thick;wall.offset=-1.
    bevel=ob.modifiers.new('Rounded arris','BEVEL')
    bevel.width=thick*.34;bevel.segments=3;bevel.angle_limit=.64
    return ob

def _rim(label,fn,u,v,mat,r=.0018,n=90):
    c.lines(label,[[fn(u(t/n),v(t/n)) for t in range(n+1)]],r,mat)

def _band(label,fn,v,mat,r=.0018,n=120):
    _rim(label,fn,lambda x:x,lambda x:v,mat,r,n)

def _chevron(a):
    return max(0,1-abs(a))**1.25

def _helm_supports():
    # Tall dark collar beneath a three-level neck defence.
    c.cloth('Standing collar',[(1.422,.123,.104,0.,0.),(1.509,.104,.099,0.,-.006),
           (1.57,.082,.073,0.,-.009),(1.655,.079,.073,0.,-.011)],mail,13,.017,.002,108)
    for j in range(3):
        def neck(u,v):
            a=TAU*u;front=max(cos(a),0)
            x=(.193-.033*j-(.052 if j==0 else .039)*v)
            r=(.156-.021*j-(.030 if j==0 else .026)*v)
            z=1.496+j*.034+v*.042-(.080 if j==0 else .069 if j==1 else .053)*front**2
            z+=v*(.009*front**2)
            if j==0:z-=.029*front**13*(1-v)
            return (x*sin(a),-.012-r*cos(a),z)
        _surface('Gorget',neck,steel,152,14)
        _band('Rolled edge',neck,.006,edge,.0024)
        _band('Incised groove',neck,.16,iron,.00088)
        for a in (.069,.144,.343,.413):
            for s in [a,-a]:
                _stud(neck(s,.32),.0036)
        if j==0:
            _band('Collar hairline',neck,.22,brass,.00073)
            _stud(neck(0,.18),.005)
        if j==2:_band('Neck return',neck,1,leather,.0045)

def _cuirass():
    # Pronounced high chest, hollow below the rib cage, a raised medial keel.
    stations=[(1.018,.158,.106,.132,.003),(1.097,.147,.098,.118,.002),
              (1.178,.164,.112,.129,.002),(1.265,.184,.128,.158,.002),
              (1.349,.196,.126,.165,.006),(1.406,.198,.119,.143,.01),
              (1.476,.192,.102,.109,.012),(1.516,.133,.086,.089,.006)]
    def hull(a,z,extra=0):
        w,back,d,y0=_curve(z,stations)
        front=max(0,cos(a));x=sin(a);t=(z-1.02)/.495
        keel=(.016*front**10+.006*exp(-abs(x)*36)*front)*sin(t*pi)
        # Light, irregular hammering around the waist and ribs.
        dent=.00045*(sin(16*a+z*38)+.6*cos(33*a-17*z)+.52*sin(7*a-62*z))
        rear=max(-cos(a),0)
        spine=.006*rear**20*exp(-abs(x)*32)+.0019*exp(-abs(abs(x)-.052)*64)*rear
        f=extra+dent+keel+spine
        return ((w+f)*x,y0-(back+(d-back)*front**.9+f)*cos(a),z)
    def body(u,v):
        a=u*TAU;z=1.046+.470*v
        return hull(a,z)
    _surface('Globe breast and back',body,steel,248,70)
    for s in [-1,1]:
        _rim('Flutes of the back',body,lambda t:.5+s*(.017+.123*t*t),lambda t:.066+.83*t,edge,.0015)
        _rim('Spine groove',body,lambda t:.5+s*(.011+.123*t*t),lambda t:.066+.83*t,iron,.00076)
        a=s*.234
        _rim('Side return',body,lambda t:a,lambda t:t,iron,.0023)
        for z in [.29,.42,.52,.67]:
            _stud(body(a+s*.009,z),.004)
    # A pointed plackart carries a fan of shallow repousse flutes.
    def front(u,v):
        a=(u-.5)*3.21
        peak=.099*_chevron(a/.665)+.037*_chevron((abs(a)-.736)/.26)
        peak+=.012*_chevron((abs(a)-1.12)/.165)
        z=1.079+v*(.129+.061*cos(a)+peak)
        k=abs(a)/(.58+.42*v)
        height=.0014*sin(33*a+v)*(.35+.65*v)
        for ang in (.02,.23,.431,.641,.847,1.046):
            height+=.0081*exp(-abs(k-ang)*25)*(1.-.51*v)
        return hull(a,z,.0075+height)
    _surface('Fluted plackart',front,steel,224,42,False,.004)
    _band('Folded edge of plackart',front,1.,edge,.0028,216)
    _band('Groove at the flutes',front,.945,iron,.0009,216)
    _band('Brass wire',front,.961,brass,.00068,216)
    for s in [-1,1]:
        for a in (.096,.217,.329,.452):
            _stud(front(.5+s*a,.875),.0037)
    # Below the belt, each plate is deeper than its neighbour.
    for j in range(4):
        def skirt(u,v):
            a=u*TAU;w=.183+.013*j-.018*v;d=.151+.011*j-.015*v
            z=1.059-j*.037+.052*v-.014*sin(a)**2+.005*cos(a*4)
            if j==0:
                z-=v*.023
                d-=.014*v
            flute=.0043*exp(-abs(sin(8*a))*3.4)
            return ((w+flute)*sin(a),-(d+flute)*cos(a),z)
        _surface('Waist lame',skirt,steel,192,8)
        _band('Rolled fauld',skirt,.015,edge,.0024)
        _band('Scored line',skirt,.14,iron,.0007)
        for a in (.084,.169,.309,.444):
            for s in [-1,1]:_stud(skirt(a*s,.33),.0035)

def _hip():
    rows=c.cloth('Mail skirt',[(.755,.231,.168,0.,.003),(.853,.223,.162,0.,0.),(.977,.208,.149,0.,-.001),
               (1.054,.161,.112,0.,0.)],mail,21,.036,.018,160)
    _mail_fall(rows)
    for s in (-1,1):
        for j in range(4):
            def drape(u,v):
                a=.049+1.201*u;t=(3-j+v)*.25
                z=.792+(3-j)*.043+.057*v+.024*u+.029*(1-t)*(2*u-1)**2
                z-=.018*(1-t)*_chevron((u-.44)*6)
                k=(u-.49)*5
                f=.005*exp(-abs(sin(pi*k))*4.3)
                return (s*(.223+.029*(1-t)+f)*sin(a),
                        -.019-(.171+.027*(1-t)+f)*cos(a)-.007*sin(v*pi),z)
            def lam(u,v):return drape(1-u if s<0 else u,v)
            _surface('Tasset',lam,steel,108,9,False,.0034)
            _band('Tasset rim',lam,.015,edge,.0022)
            _band('Tasset chasing',lam,.138,brass if not j else iron,.00083)
            for u in [.062,.94]:_stud(lam(u,.415),.004)
            if j==3:
                _stud(drape(.44,.26),.0045)
                _band('Foot of tasset',lam,.205,iron,.00079)
        for a in (.425,.945):
            def strap(u,v):
                t=a+.125*(u-.5)
                z=.927+.081*v
                f=.009*sin(pi*v)+(.018*v if a>.6 else 0.)
                return (s*(.245-.045*v+f)*sin(t),-(.19-.019*v+f)*cos(t)-.025+.015*v,z)
            def leatherwork(u,v):return strap(u if s>0 else 1-u,v)
            _surface('Tasset suspension',leatherwork,leather,9,7,False,.0043)
            for v in (.115,.81):_stud(strap(.5,v),.004)

def _shoulder(s):
    # Several sliding lames, with the lower edges turned up near the armpit.
    for j in range(4):
        def lame(u,v):
            a=TAU*u
            t=j-v
            r=.111-.0023*t-.009*v+.003*exp(-abs(sin(7*a)) * 2.6)
            z=1.417-.036*j+.052*v+.032*sin(a)**2-.026*s*sin(a)
            return (s*(.239+.009*t)+r*sin(a),-.006-(r+.008)*cos(a),z)
        _surface('Pauldron lame',lame,steel,132,10)
        _band('Pauldron lip',lame,.005,edge,.0024)
        _band('Pauldron groove',lame,.144,iron,.00076)
        for a in (.047,.187,.314,.412):_stud(lame(a*s,.31),.0038)
    def shell(u,v):
        a=TAU*u
        h=v*1.566;f=max(0,cos(a));out=s*sin(a)
        r=cos(h)*(.141-.014*max(out,0))
        r+=.0065*exp(-abs(sin(6.5*a+.47*sin(a)))*3.4)*sin(v*pi)
        z=1.461+.119*sin(h)-cos(h)**2*(.047*f**6+.023*out+.025*max(-cos(a),0)**6)
        z+=.019*(1-v)*max(-out,0)**2
        return (s*.226+r*sin(a),-.003-r*cos(a),z)
    _surface('Fluted shoulder vault',shell,steel,190,34)
    _band('Rolled shoulder vault',shell,0.,edge,.0031)
    _band('Shoulder engraving',shell,.053,iron,.00092)
    _band('Shoulder piping',shell,.065,brass,.00077)
    for a in (.014,.094,.168,.265,.329,.388,.474,.56):
        _stud(shell(s*a,.098),.0043)
    _stud((s*.226,-.003,1.581),.005)


def _stud(p,r):
    _studs.append((V(p),r))

def _fasteners():
    # Packed instance geometry keeps the Outliner compact.
    vertices=[];faces=[]
    for p,r in _studs:
        n=12
        vertices.extend(((p.x,p.y,p.z-r),(p.x,p.y,p.z+r)))
        o=len(vertices)
        for k in range(5):
            t=(k-2)*pi/6
            for j in range(n):
                a=j*TAU/n
                vertices.append((p.x+r*sin(a)*cos(t),p.y-r*cos(a)*cos(t),p.z+r*sin(t)))
                q=o+k*n+j;b=o+k*n+(j+1)%n
                if k>0:faces.append((q-n,b-n,b,q))
                else:faces.append((q,o-2,b))
                if k==4:faces.append((q,b,o-1))
    c.mesh('Peened latten rivets',vertices,faces,brass)

def _belt():
    def belt(u,v):
        a=u*TAU;w=.187-.021*v;front=max(cos(a),0)
        d=.153-.024*v+(.009+.014*v)*front**1.9
        return (w*sin(a),-d*cos(a),1.067+.041*v-.013*cos(a+.66))
    _surface('Breast girdle',belt,leather,176,6,True,.006)
    for v in (.066,.938):_band('Rolled strap edge',belt,v,leather,.0013)
    for i in range(5,96,3):_stud(belt(i/100,.495),.003)
    for j in range(2):
        x,y,z=belt(.052+.011*j,.52)
        _stud((x,y-.001,z),.0028)
    buckle=[(-.031,.019),(-.031,.026),(.017,.026),(.033,.017),(.033,0),
            (.033,-.017),(.017,-.026),(-.031,-.026),(-.031,.025)]
    c.lines('Cast frame',[[(x,-.167+.22*z,1.078+z) for x,z in buckle],
            [(-.031,-.17,1.077),(.003,-.171,1.074),(.038,-.169,1.078)]],.0035,brass)
    def end(u,v):
        w=(u-.5)*.034
        y=.226-.089*v**2+.014*sin(pi*v)
        return (-.074+.018*sin(v*5.4+1.5)+w,-y,.847+.249*v-abs(w)*(.81-v))
    _surface('Loose billet',end,leather,9,35,False,.005)
    for a in [.22,.5,.78]:_stud(end(a,.04),.0021)
    _band('Tip',end,.008,brass,.0024,12)

def _mail_fall(rows,parent=None):
    # Each link alternates its lean and row offset.
    verts=[];faces=[];count=len(rows[0])
    for j in range(10):
        for i in range(count):
            a=TAU*(i+.5*(j%2))/count
            t=j*.28;k=int(t)
            def outline(l):
                p=V(rows[l][i])
                return p.lerp(V(rows[l][(i+1)%count]),.5*(j%2))
            x,y,z=outline(k).lerp(outline(k+1),t-k)
            if not parent and abs(sin(a))<.034:continue
            along=V((.232*cos(a),.173*sin(a),0)).normalized()
            normal=V((sin(a),-cos(a),0));base=V((x,y,z-.003))+normal*.002
            cross=V((0,0,.77))+normal*(.65 if j%2 else -.65)
            axis=along.cross(cross)
            o=len(verts)
            for k in range(12):
                theta=k*TAU/12
                radial=along*cos(theta)+cross*sin(theta)
                for h in range(4):
                    phi=h*TAU/4
                    verts.append(base+radial*(.0056+.00135*cos(phi))+axis*(.00135*sin(phi)))
                    q=o+4*k+h;r=o+4*k+(h+1)%4
                    faces.append((q,o+((q-o+4)%48),o+((r-o+4)%48),r))
    c.mesh('Linked mail fringe',verts,faces,mail,parent)

def harness():
    global _studs
    _studs=[]
    _cuirass()
    _helm_supports()
    _hip()
    _shoulder(-1)
    _shoulder(1)
    _belt()
    _fasteners()

