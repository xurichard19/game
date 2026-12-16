"""Greywater Bay gait mathematics. Metres, seconds and radians.

Sagittal points are x + z*j. Negative x is forward. The phase origin is a
hind foot landing. See docs/assets.md for equine timing references.
"""
from dataclasses import dataclass
from math import sin, cos, pi, acos, sqrt, radians
from cmath import rect, phase

FPS = 30
TAU = 2*pi
LEGS = ('HL', 'FL', 'HR', 'FR')
SIDE = {'L': -1, 'R': 1}


@dataclass(frozen=True)
class Stride:
    name: str
    frames: int
    length: float
    # Impact and breakover end in the order HL, FL, HR, FR.
    impact: tuple
    support: tuple
    lift: tuple
    lead: str = ''

    def timing(self, leg):
        i = LEGS.index(leg)
        return self.impact[i]/self.frames, self.support[i]/self.frames

    @property
    def speed(self):
        return self.length*FPS/self.frames


GAITS = (
    Stride('Walk', 32, 1.60, (0, 8, 16, 24), (20, 20, 20, 20), (.106, .121)),
    Stride('Trot', 22, 2.08, (0, 11, 11, 0), (9, 9, 9, 9), (.156, .155)),
    Stride('Canter L', 20, 2.64, (5, 10, 0, 5), (9, 8, 9, 9), (.175, .163), 'L'),
    Stride('Canter R', 20, 2.64, (0, 5, 5, 10), (9, 9, 9, 8), (.175, .163), 'R'),
)


def smooth(u):
    u = max(0., min(1., u))
    return u*u*(3 - 2*u)


def profile(t, keys):
    # Smoothly joined extrema, flat at impact.
    for (a, y), (b, z) in zip(keys, keys[1:]):
        if t <= b:
            return y + (z-y)*smooth((t-a)/(b-a))
    return keys[-1][1]


def trunk(gait, t):
    """Heights at the shoulder and hip, poll pitch, head pitch, side shift,
    roll, pelvic yaw and tail lift/swish. The head articulates at the poll.
    """
    w = TAU*t
    if gait.name == 'Walk':
        front = -.016*cos(2*(w-TAU*.31))
        rear = -.034*cos(2*(w-TAU*.06))
        poll = -.074 - .115*cos(2*(w-TAU*.53))
        nose = -.039 - .043*cos(2*(w-TAU*.60))
        drift, roll, yaw = .018*cos(w-.2), .032*sin(w-1.3), -.071*cos(w-.38)
        tail = .034+.012*sin(2*w+.4), .100*sin(w-1.04)+.023*sin(2*w+.51)
    elif not gait.lead:
        front = .006-.042*cos(2*(w-TAU*.20))
        rear = .004-.041*cos(2*(w-TAU*.19))
        poll = -.027 + .019*cos(2*(w-TAU*.27))
        nose = -.003 - .029*sin(2*w-.85)
        drift, roll, yaw = -.009*sin(w+.38), .022*sin(w+.10), -.054*cos(w-.26)
        tail = .144+.040*sin(2*w-.54), .088*sin(w-.22)+.017*sin(3*w)
    else:
        sign = SIDE[gait.lead]
        front = .001-.071*cos(w-TAU*.55)
        rear = -.004-.068*cos(w-TAU*.29)
        poll = -.064-.116*cos(w-TAU*.59)
        nose = -.033-.064*cos(w-TAU*.68)
        drift, roll, yaw = .018*sign*sin(w-1.2), -.041*sign*sin(w-1.03), .054*sign*sin(w-.25)
        tail = .209+.076*sin(w-.32), sign*(.045+.087*sin(w-.55))
    return front, rear, poll, nose, drift, roll, yaw, tail


def recovery(gait,leg,p,d,toe,heel,mid):
    """Forefoot path with a continuous heel lift, swing and reach."""
    walk = gait.name=='Walk'
    lead = gait.lead==leg[1]
    u = max(0.,(p-d)/(1-d))
    support = min(1.,p/d)
    # Let the heel start to rise before the toe leaves the road. One
    # smooth arc through toe-off avoids a separate kick at the transition.
    roll = (3.7 if walk else 2.65)/gait.frames
    crest = .28 if walk else .30
    peak = 56 if walk else (75 if lead else 69)
    release = smooth((p-d+roll)/(roll+crest*(1-d)))
    angle = peak*release
    if u>crest:
        angle = profile(u,[(crest,peak),(.845,-4.),(1.,0.)])
    a = radians(angle)
    # Carry the hoof back under the elbow and then sweep forward. The
    # ground-relative velocity is zero at both ends of the swing.
    travel = smooth(u)+(.068 if gait.lead else .026 if walk else .017)*sin(pi*u)**2
    x = mid+gait.length*(p-d/2-travel)
    x -= toe*(1-cos(a))*(1-smooth(u/.45))
    arc = (.17 if gait.lead else .070 if walk else .125)*(1.06 if lead else 1.)
    height = arc*sin(pi*u)**1.6*(1+(.54 if gait.lead else .14)*cos(pi*u))
    # Blend between the low points of the toe and heel only in the air.
    # A hard maximum makes the ankle change velocity as the sole levels.
    lo,hi = toe*sin(a),-heel*sin(a)
    z = height+.5*(lo+hi+sqrt((lo-hi)**2+(.055*sin(pi*u))**2))
    # The carpus leads the fold. The fetlock follows as the hoof passes
    # underneath, then the lower leg opens before the heel settles.
    load = sin(pi*support)**1.5
    apex = .435 if gait.lead else .36
    fold = smooth((p-d+roll)/(roll+apex*(1-d)))
    if u>apex:
        fold = 1-smooth((u-apex)/(.89-apex))
    k = 1.6-2.1*load+(48 if walk else 72 if lead else 65 if gait.lead else 70)*fold
    b = 23+(14 if walk else 18)*load-9*release*(1-smooth((u-.31)/.44))-8*sin(pi*u)**2
    return complex(x,z),a,radians(b)-a,radians(k),.009*sin(pi*u)**2,p


def blade_motion(gait,when):
    walk = gait.name=='Walk'
    if gait.lead:
        return -.097*cos(TAU*(when+.022)), -.012-.024*cos(TAU*(when-.55))
    sweep = -(.083 if walk else .089)*cos(TAU*(when+(.058 if walk else .104)))
    lift = (.013 if walk else .019)*sin(TAU*(when-.46))-.004
    return sweep,lift


def foot(gait, leg, t, toe, heel, refine=False, flow=False):
    """Return ground anchor and hoof, pastern and knee angles.

    The planted sole stays fixed in moving space. In late stance the heel
    rises about the actual front edge of the V6 sole. During swing the toe
    clears first, then the heel leads by a few degrees on approach.
    """
    fore = leg[0]=='F'
    lead = leg[1]==gait.lead
    at, d = gait.timing(leg)
    p = (t-at) % 1
    u = max(0., (p-d)/(1-d))
    push = max(0., (p/d-.805)/.195)
    walk = gait.name=='Walk'
    mid = -.488 if fore else .545
    if gait.name=='Trot':
        # Leave room for the oncoming hind toe as the fore heel comes up.
        mid += -.032 if fore else .032
    if gait.lead:
        mid += (-.063 if lead else .058) if fore else (-.075 if lead else .064)
    if fore and flow:
        # Keep the fore heel clear of the advancing hind toe at breakover.
        mid -= .034 if walk else 0. if gait.lead else .017
        return recovery(gait,leg,p,d,toe,heel,mid)
    # Constant velocity between impacts, greater early folding of the forelimb.
    travel = smooth(u) + (.045 if fore else -.034)*sin(pi*u)**2
    x = mid+gait.length*(p-d/2-travel)
    arc = gait.lift[int(fore)]*(1.06 if lead else 1)
    if refine and fore:
        arc *= .77 if walk else .85
    clearance = arc*sin(pi*u)**1.43 * (1+.22*cos(pi*u))
    if not u:
        a = (37 if fore else 42)*push**2
    else:
        peak = (77 if walk else 94) if fore else (68 if walk else 82)
        start = 37 if fore else 42
        # Cubic Hermite continuation of the toe pivot into early swing.
        crest = .215 if fore else .18
        if refine and fore:
            peak = 65 if walk else 80
            crest = .24
        v = min(1., u/crest)
        a = start + (peak-start)*smooth(v) + 2*start*(1-d)*crest/(.195*d)*v*(1-v)**2
        if u>crest:
            a = profile(u, [(crest, peak), (.825, -8 if fore else -5), (1, 0)])
    a = radians(a)
    x -= toe*(1-cos(a))*(1-smooth(u/.36))
    z = clearance+max(toe*sin(a), -heel*sin(a))
    # The loaded pastern drops towards the ground under the horse's weight.
    load = sin(pi*min(1.,p/d))**1.35
    b = radians((23 if fore else 27) + (14 if walk else 20)*load
                - 10*smooth(push) * (1-smooth(u/.28))
                - (7 if fore else 5)*sin(pi*u)**2) - a
    if fore:
        k = (2.4-3.4*load + (13 if walk else 16)*smooth(push)*(1-smooth(u/.33))
             + (58 if walk else 74)*profile(u, [(0,0),(.35,1),(.805,0),(1,0)]))
        if refine:
            # Gradual folding and early re-extension avoid tucking the knee
            # into the chest and flicking the hoof just before landing.
            k = (1.9-2.1*load + 12*smooth(push)*(1-smooth(u/.38))
                 + (55 if walk else 78)*profile(u,[(0,0),(.33,1),(.835,0),(1,0)]))
    else:
        k = -(32 + 8*load - 14*smooth(push)*(1-smooth(u/.43))
              + (42 if walk else 53)*profile(u, [(0,0),(.405,1),(.94,0),(1,0)]))
    width = (.014 if fore else .021)*sin(pi*u)**2
    return complex(x,z), a, b, radians(k), width, p


def bend(start, end, l1, l2, direction):
    """Pick the anatomical branch of a two-link chain in the sagittal plane."""
    delta = end-start
    r = abs(delta)
    c = (r*r+l1*l1-l2*l2)/(2*r*l1)
    return start+rect(l1, phase(delta)+direction*acos(min(1.,max(-1.,c))))


def limb(fore, shoulder, fetlock, lengths, knee, lateral):
    """Solve upper leg and cannon with prescribed carpal or hock flexion.
    Reserve a small bend at full reach to keep the live IK off its singularity.
    """
    upper, lower, cannon = lengths
    d = abs(fetlock-shoulder)
    lower = sqrt(lower*lower-lateral*lateral)
    chain = abs(lower+rect(cannon,knee))
    margin = d - (upper+chain-.009)
    relax = .5*(margin+sqrt(margin**2+.00009))
    if fore:
        shoulder += relax*(fetlock-shoulder)/d
    else:
        # Hock and stifle unfold together during propulsion.
        chain = min(lower+cannon-.001, chain+relax)
        knee = -acos(max(-1.,min(1.,(chain**2-lower**2-cannon**2)/(2*lower*cannon))))
    if abs(fetlock-shoulder) > upper+chain+.0001:
        raise ValueError(('hind reach',shoulder,fetlock,upper+chain))
    joint = bend(shoulder, fetlock, upper, chain, 1 if fore else -1)
    carpus = joint + (fetlock-joint)*lower/(lower+rect(cannon,knee))
    return shoulder, joint, carpus
