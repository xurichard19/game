"""Marble tunic and belted dress built over the posed figure in metres."""
import numpy as np
import Characters as c
from numpy import sin, cos, exp, pi


def _falloff(x, radius):
    return exp(-(x/radius)**2)


def _ease(x):
    x = np.clip(x, 0., 1.)
    return x*x*(3.-2.*x)


def _profile(t, keys):
    """Interpolate circumferences with non-uniform cubic Hermite tangents."""
    p = np.asarray(keys)
    u, vals = p[:, 0], p[:, 1:]
    slopes = np.gradient(vals, u, axis=0)
    i = np.clip(np.searchsorted(u, t)-1, 0, len(u)-2)
    dt = (u[i+1]-u[i])[..., None]
    v = (t-u[i])[..., None]/dt
    a = vals[i] + v*dt*slopes[i]
    b = vals[i+1] - (1.-v)*dt*slopes[i+1]
    return np.moveaxis((1.-v)**2*(vals[i]+2*v*a) + v*v*(vals[i+1]+2*(1.-v)*b), -1, 0)


def _piece(name, x, y, z, edge=.0035, loop=True):
    data = np.stack(np.broadcast_arrays(x, y, z), axis=-1)
    o = c.grid(name, data.tolist(), c.stone, closed=loop, sub=1)
    if edge:
        mod = o.modifiers.new('Return along the edge', 'SOLIDIFY')
        mod.thickness = edge
        mod.offset = -1
    return o


def _pleat(v):
    # Broad rounded ridges separated by an undercut slit and a fine lip.
    return .74*cos(v) - .24*cos(2*v+.9) + .14*cos(3*v+1.24) - .07*sin(4*v-.52)


def _dress(rage, belt):
    a = np.linspace(-pi, pi, 432, endpoint=False)[None, :]
    t = np.linspace(0., 1., 157)[:, None]
    # Ground gathers, supporting leg, hip and belt.
    if not rage:
        keys = [
            (0., .265, .201, -.044, .013), (.023, .246, .197, -.045, .012),
            (.065, .207, .173, -.038, .019), (.209, .172, .146, -.020, .009),
            (.44, .154, .136, .001, -.004), (.68, .159, .136, .020, -.002),
            (.82, .158, .129, .022, .000), (.95, .134, .113, .009, -.003),
            (1., .112, .094, .005, -.005)]
    else:
        keys = [
            (0., .36, .276, -.006, -.014), (.027, .328, .24, -.006, -.018),
            (.089, .287, .213, .003, -.016), (.267, .257, .216, .014, -.029),
            (.497, .248, .195, .009, -.057), (.601, .245, .181, .002, -.059),
            (.773, .188, .152, -.011, -.034), (.94, .14, .122, -.005, -.048),
            (1., .113, .104, .0, -.063)]
    w, d, x0, y0 = _profile(t, keys)
    floor = _falloff(t, .073)
    hip = _falloff(t-.90, .127)
    front = _ease(1.7*cos(a))
    lift = _falloff(a-(.655 if not rage else -.365), .226)
    z = .011 + (belt-.011)*t
    z = z + floor*(.049*lift + .008*cos(18*a+2*sin(4*a))+.004*sin(27*a-1.4))
    z += hip*(.007*sin(4*a)+.009*sin(2*a+1))
    # Gravity pulls the panels into different directions at the hip and ankle.
    wind = (1.-t)**2*(.75+.26*sin(2*a-1.))- .175*sin(t*pi)
    if rage:
        wind = -.106*sin(3*a+.2)*sin(t*pi) + .225*(1.-t)**2
    bias = .057*sin(6*a+1.47*t)+.024*sin(10*a-2.1*t)
    theta = a + bias + wind + .025*sin(5*a+9*t)*sin(t*pi)
    # Increased fold count near the cinch, longer shadows below the knee.
    p = 21*theta + 1.06*sin(4*theta-3*t) + .39*sin(9*theta+3*t)
    f = 36*theta + .91*sin(7*theta+t*4)
    broad = (.90+.28*cos(6*a+4*t)+.21*sin(9*a-6*t)) * _pleat(p)
    tuck = (.66+.48*sin(5*a-5*t)) * _pleat(f)
    rim = (.017+.011*floor)*(1.-.36*hip)*broad
    rim += (.004+.003*hip+.004*floor)*tuck
    rim += (.008+.012*floor)*sin(9*theta+2*t+.72*cos(3*a))
    rim += .012*floor*sin(93*t+5*a+2*sin(5*a))
    # Left side pulled up toward waist in looped diagonal folds.
    if not rage:
        v = (a+.84)*.34-(t-.793)
        pickup = _falloff(a+1.12,.67)*_falloff(t-.74,.245)
        rim = rim*(1.-.62*pickup)+pickup*(.027*_pleat(v*58)+.003*sin(v*137))
        # Pull the wet cloth across the bent shin.
        knee = _falloff(a+.72, .59)*_falloff(t-.443, .20)
        rim = rim*(1-.55*knee)+.035*knee
        rim *= 1.-_ease((t-.95)*21)
        x = x0 + (w+rim)*sin(a)
        y = y0 - (d+rim)*cos(a) + .065*lift*floor
    else:
        # A high forward knee, a second knee dropped back, and nested U-folds
        # hanging between the two. Keep the long stretching folds on the calf.
        high = _falloff(a+.782,.53)
        low = _falloff(a-.977,.57)
        arc = t-.342*(a+.076)**2+.133*a+.022*sin(a*6+t*7)
        hammock = _falloff(a-.032,.749)*_falloff(t-.379,.231)
        rim *= (1.-.73*high*_falloff(t-.52,.14))*(1.-.69*low*_falloff(t-.43,.139))
        rim = rim*(1.-.88*hammock)+.047*hammock*_pleat(arc*47 + .43*sin(6*a+t))
        rim += .018*high*_falloff(t-.609,.143)*_pleat((t-.112*cos(4*a+3.39))*56)
        rim *= 1.-_ease((t-.92)*13)
        x = x0 + (w+rim)*sin(a)
        y = y0 - (d+rim)*cos(a)
        x -= .018*high*_falloff(t-.55,.171)
        y -= .3*high*_falloff(t-.541,.231)+.19*low*_falloff(t-.426,.16)
        y -= .134*high*_falloff(t-.084,.235)
        y += .056*lift*floor
    _piece('Falling pleats', x, y, z, .004)
    _mantle(x,y,z,rage)


def _tunic(rage, belt):
    a = np.linspace(-pi, pi, 384, endpoint=False)[None, :]
    t = np.linspace(0.,1.,94)[:,None]
    h = .163*rage
    keys = [(0.,.113,.095,.004,-.005),
            (.116,.137,.116,.003,-.011),
            (.23,.143,.117,-.003,-.012),
            (.49,.154,.119,-.004,-.019),
            (.683,.172,.114,-.006,-.013),
            (.82,.187,.099,-.005,-.009),
            (.889,.167,.087,-.004,-.007),
            (.953,.114,.071,-.003,-.014),
            (1.,.056,.051,0.,-.021)]
    w,d,x0,y0 = _profile(t,keys)
    front = _ease(1.7*cos(a))
    z = belt-.01+(1.349-h-belt+.01)*t
    z = z+.014*sin(a+1.7)*sin(t*pi)-.019*front*t**4*cos(a)
    y0 -= h*(.347+1.28*t)
    x0 += .009*(1.-t)*sin(t*pi)
    # Paired tension fans. Folds converge where the neckline and the cord
    # restrain the cloth and flatten where it rests on the chest.
    bust = _falloff(t-.517,.205)*(_falloff(a-.464,.39)+_falloff(a+.464,.39))
    b = a+.189*sin(2*a)*(1.-2*t)+.032*cos(7*a+4*t)+.06*sin(3*a-3*t)
    p = 24*b+.46*sin(6*b+5*t)
    f = 39*b+.65*cos(6*b+t)
    swell = _falloff(t-.135,.114)
    amp = (.72+.26*cos(4*a+3*t)+.20*sin(7*a-6*t))*(1.-.58*bust)
    rim = amp*(.011*_pleat(p)+.005*_pleat(f))
    rim += .006*swell*_pleat(34*t+sin(4*a)+1.5*sin(9*a))
    rim += .013*_falloff(t-.32,.236)*sin(17*t+8*a-1.97*cos(2*a))
    rim *= (1.-_ease((t-.85)*6.7))*_ease(t*18)
    x = x0+(w+rim)*sin(a)
    y = y0-(d+rim)*cos(a)-.034*bust
    _piece('Gathered tunic',x,y,z)
    u = np.linspace(0,1,30)[:,None]

    radius = .111-.056*u+.004*sin(16*u+sin(6*a)+.64*cos(4*a))
    drop = .046*(1.-u)*front*(1.-np.abs(sin(a)))**2
    _piece('Folded neckline', radius*sin(a), -.019-1.62*h-(.86*radius)*cos(a)-drop*.62,
           1.303-h+.052*u-drop+.007*sin(a+1.3))
    u = np.linspace(0.,1.,36)[:,None]
    r = .01*sin(pi*u)+.004*sin(17*u+1.34*cos(3*a)+.35*sin(7*a+3*u))
    z = belt-.024+.046*u+.009*sin(3*a)+.007*cos(5*a+u)
    _piece('Wrapped sash',.004+(.134+r)*sin(a),-.006-.347*h-(.11+r)*cos(a),z,.005)


def vestments(rage):
    belt = 1.052 if not rage else .888
    _dress(rage, belt)
    _tunic(rage, belt)


def _mantle(x,y,z,rage):
    """An overskirt caught under the knot, hanging loose across the thigh."""
    data=np.stack((x,y,z),axis=-1)
    def base(a,t):
        i=(a+pi)*(x.shape[1]/(2*pi))
        j=np.clip(t*(x.shape[0]-1),0,x.shape[0]-1.001)
        I=i.astype(int)
        J=j.astype(int)
        u=(i-I)[...,None]
        v=(j-J)[...,None]
        return (1.-v)*((1.-u)*data[J,I]+u*data[J,I+1])+v*((1.-u)*data[J+1,I]+u*data[J+1,I+1])
    u=np.linspace(0.,1.,169)[None,:]
    v=np.linspace(0.,1.,106)[:,None]
    # Sweep from back left and return to the sash at the front.
    lower=.174+.815*u**2.4+.005*sin(15*u)
    anchor=-2.41+2.35*u
    a=anchor+.148*sin(v*pi)*sin(u*pi)-.04*v
    t=lower*(1.-v)+.997*v
    if rage:
        a=-2.26+2.1*u+.061*sin(v*pi)
        lower=.103+.514*u+.07*sin(3.3*u)+.041*sin(7*u)
        t=lower*(1.-v)+.98*v
    points=base(a,t)
    for _ in range(22):
        points[:,1:-1]=.54*points[:,1:-1]+.23*(points[:,:-2]+points[:,2:])
    if rage:
        q=(t-.53+.21*(a+.823)**2-.019*cos(5*a))
        bias=sin(4.3*a+v*3.2)
        phase=47*q+.48*bias
        phase+=4.*sin(3.*v)*cos(2.*a)
        dist=(.042+.031*_pleat(phase)+.006*sin(2.5*phase+1.8*a)+.009*sin(8*a+4*t))
    else:
        phase=25*v+1.2*sin(u*4.-v*2)+.45*sin(3*a+t*9)
        dist=(.024+.019*_pleat(phase)+.004*sin(2.2*phase+2*a)+.006*sin(8*a+4*t))
    dist*=(_ease(u*8.)*_ease((1.-u)*9.)*_ease((1.-v)*5.))**.69
    # Roll the free hem out, then turn the edge under.
    dist+=.011*_falloff(v-.038,.042)*sin(pi*u)
    dist-=.008*(_ease((.05-u)*20)+_ease((u-.95)*20)+_ease((v-.93)*15))
    _piece('Draped overfold',points[...,0]+sin(a)*dist,points[...,1]-cos(a)*dist,points[...,2],.006,False)


