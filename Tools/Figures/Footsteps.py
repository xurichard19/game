"""Retarget measured motion to the Wynd cast. Metres, Blender -Y forward."""
from math import cos, sin, sqrt, pi, radians, degrees, atan2
from pathlib import Path
import numpy as np
from mathutils import Vector as V, Quaternion as Q, Euler

SIDES = ((-1, '.R'), (1, '.L'))

def ramp(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)

def angles(x=0.,y=0.,z=0.):
    return Euler(tuple(radians(a) for a in (x,y,z))).to_quaternion()

def yaw(a):
    return Q((0,0,1),a)

def hinge(upper, lower, target, bend):
    # The pole determines which way the elbow or knee points.
    u = target.normalized()
    v = (bend-u*bend.dot(u)).normalized()
    d = min(target.length,upper.length+lower.length-.0001)
    a = (upper.length_squared-lower.length_squared+d*d)/(2*d)
    middle = u*a + v*sqrt(max(0.,upper.length_squared-a*a))
    q = upper.rotation_difference(middle)
    return q,lower.rotation_difference(u*d-middle)


# Contacts marked on the original 120 Hz timeline, before resampling.
# A pair brackets a period of support. Some overlap during weight transfer.
WALK = [(6,57),(65,128),(131,181),(193,253),(254,304),(310,368),
        (359,426),(421,495),(497,550),(560,623),(624,675),(687,756),
        (753,807),(812,906),(893,955),(958,1014),(1022,1072),(1083,1144),
        (1147,1201),(1209,1268),(1265,1328),(1314,1379),(1372,1435),
        (1447,1508),(1511,1561),(1572,1631),(1636,1685),(1697,1755),
        (1751,1818),(1799,1892),(1884,1951)]
SLOW = [(1406,1525),(1511,1609),(1598,1691),(1684,1776),(1764,1876),
        (1845,1938),(1917,1980),(1977,2078),(2025,2133),(2130,2221),
        (2214,2303),(2299,2389),(2379,2462),(2446,2505),(2507,2617),(2556,2699)]
# Each excerpt includes an outward walk, a continuous change of direction
# and a return. Start/end support, stride scale, playback rate, waiting frames.
PROFILES = {
    'ValeKnight':   (14,30,.867,.94,37),
    'ValeWatchman': (0,14,.770,.887,76),
    'ValeWatcher':  (7,22,.696,.826,50),
    'ValeSorcerer': (0,15,.89,.99,60),
}
# Boot centres in the turnaround steps. The capture shoes were much
# shorter. Open the inside step so a sabaton can clear the opposite shin.
PIVOTS = {
    'ValeKnight':{1209:(.14,-2.91,5),1265:(-.114,-3.16,-53),1314:(.056,-3.545,-100),
                  1372:(.09,-3.055,-176),1697:(-.154,.30,-173),
                  1751:(.108,.70,-104),1799:(.164,.43,-27)},
    'ValeWatchman':{254:(-.225,-2.13,7),310:(.012,-2.235,47),359:(.108,-2.70,137),
                    421:(-.11,-2.10,176),687:(-.10,-.36,177),
                    753:(.203,.09,-169),812:(.011,.425,-65)},
    'ValeWatcher':{753:(-.234,-2.34,7),812:(-.06,-2.73,102),893:(.22,-2.324,177),
                   1209:(-.128,-.13,173),1265:(.142,.106,124),1314:(-.03,.492,76)},
    'ValeSorcerer':{1764:(-.158,-2.05,-5),1845:(.139,-2.44,-59),1917:(.106,-2.10,-112),
                    1977:(-.19,-2.45,-173),2299:(-.12,-.65,174),
                    2446:(-.10,-.18,-127),2507:(-.011,.22,-54)},
}

def clamp(x,low,high):
    return max(low,min(high,x))

def wrap(a):
    return (a+pi)%(2*pi)-pi

class Performance:
    def __init__(self,a):
        self.a=a
        begin,end,self.scale,self.rate,self.delay=PROFILES[a.name]
        self.offset=1380 if a.mage else 0
        self.marks=(SLOW if a.mage else WALK)[begin:end+1]
        prefix='36_02_' if a.mage else '38_04_'
        with np.load(Path(__file__).with_name('WalkTakes.npz'),allow_pickle=False) as src:
            self.data={n[len(prefix):]:src[n].astype(float) for n in src if n.startswith(prefix)}
        self.first=self.marks[0][0]
        self.last=self.marks[-1][0]
        self.end=self.last+(94 if a.mage else 69)
        self.frames=round((self.end-self.first)/(4*self.rate))
        self.base=round(self.at('facing',self.first+60)/pi)*pi
        self.axis=yaw(-self.base)
        self.lead=-1 if begin%2==0 else 1
        # Keep the pelvis in the assigned lane but retain lateral motion
        # about the walking line. Turn with the performer, not a timer.
        points=self.data['hips']
        self.mid=float(np.median(points[:,0]))
        self.origin=self.at('ankle'+('R' if self.lead<0 else 'L'),self.first+23)[1]
        final=self.lead*(-1)**(end-begin)
        self.return_y=self.at('ankle'+('R' if final<0 else 'L'),self.last+20)[1]
        self.rest_height=np.percentile(points[:,2],89)
        self.contacts={-1:[],1:[]}
        for i,(start,stop) in enumerate(self.marks):
            s=self.lead*(-1)**i
            tag='R' if s<0 else 'L'
            t=(start+stop)*.5
            p=self.position('ankle'+tag,t)
            v=self.axis@V(self.at('toe'+tag,t))
            angle=atan2(v.x,-v.y)
            facing=self.at('pelvis',t)-self.base
            angle=facing+clamp(wrap(angle-facing),-.46,.46)*.78
            p+=yaw(angle)@V((s*(.062 if a.knight else .056),0,0))
            if start in PIVOTS[a.name]:
                x,y,az=PIVOTS[a.name][start]
                p,angle=V((x,y,0)),radians(az)
            if i==0 or i==len(self.marks)-1:
                p,angle=self.stand(s),0.
            self.contacts[s].append((start,stop,p,angle))
        # A quiet step out of the rest stance and a trailing foot that
        # gathers under the hips once the return is complete.
        free=-self.lead
        self.contacts[free].insert(0,(self.first-100,self.first+10,self.stand(free),0.))
        for s,marks in self.contacts.items():
            if marks[-1][0]!=self.last:
                marks.append((self.end-6,self.end+90,self.stand(s),0.))
        # One clean, same-foot stride for the separate in-place action.
        self.loop=(1511,1684) if a.mage else (1022,1147) if a.knight else (497,624) if a.bent else (65,193)
        a.steps=round((self.loop[1]-self.loop[0])/(4*self.rate))
        a.stride=abs(self.position('hips',self.loop[1]).y-self.position('hips',self.loop[0]).y)
        self.ground={s:self.contact_track(s) for s in self.contacts}
        # A longer leg would snap straight for a frame if we only limited
        # hip height at full extension. Spread the dip into neighbouring
        # frames, respecting the lower of the two legs' reach limits.
        self.heights=None
        self.times=np.linspace(self.first,self.end,self.frames+1)
        raw=np.array([self.sample(t)[1][0].z for t in self.times])
        kernel=np.exp(-.5*(np.arange(-5,6)/1.65)**2)
        smooth=np.convolve(np.pad(raw,5,mode='edge'),kernel/kernel.sum(),'valid')
        dip=np.pad(np.maximum(smooth-raw,0),6)
        self.heights=smooth-np.maximum.reduce([
            dip[6+k:6+k+len(raw)]*np.exp(-.5*(k/2.1)**2) for k in range(-6,7)])

    def stand(self,s):
        p=self.a.joints['Foot.R' if s<0 else 'Foot.L'].copy()
        p.z=0.
        return p

    def at(self,key,t):
        values=self.data[key]
        f=clamp((t-self.offset)*.5,0.,len(values)-1.000001)
        i=int(f)
        return values[i]+(values[i+1]-values[i])*(f-i)

    def position(self,key,t):
        x,y,_=self.at(key,t)
        home=ramp(((t-self.first)/(self.last-self.first)-.54)/.34)
        zero=self.origin+home*(self.return_y-self.origin)
        return self.axis@V(((x-self.mid)*.76,(y-zero)*self.scale,0))

    def contact_track(self,s):
        # Only the stance is fixed. The recorded ankle trajectory supplies
        # the recovery timing, lift and foot angle between supports.
        pairs=[]
        for left,right in zip(self.contacts[s],self.contacts[s][1:]):
            a=left[1]+3
            b=right[0]-7
            start=left[0]<=self.first
            stop=right[0]>=self.last
            if stop:b=right[0]-2
            if right[0]>self.last:a=self.last+6
            assert b-a>12
            k='ankle'+('R' if s<0 else 'L')
            p=self.position(k,a)
            delta=self.position(k,b)-p
            pairs.append((a,b,left[2],left[3],right[2],right[3],start,stop,p,delta))
        return pairs

    def foot(self,s,t):
        a=self.a
        p=self.stand(s)
        heading=pitch=lift=bend=window=0.
        tag='R' if s<0 else 'L'
        for first,last,u,alpha,v,beta,launch,gather,recorded,delta in self.ground[s]:
            if t<first-22:break
            if t>=last+14:
                p,heading=v,beta
                continue
            f=clamp((t-first)/(last-first),0.,1.)
            sweep=ramp(f)
            window=sin(pi*f)**2
            if not launch and not gather and delta.length>.32:
                x=(self.position('ankle'+tag,t)-recorded).dot(delta)/delta.length_squared
                sweep+=.66*window*(clamp(x,0.,1.)-sweep)
            p=u.lerp(v,sweep)
            rotation=wrap(beta-alpha)
            pivoting=ramp((abs(rotation)-.46)/1.3)
            heading=alpha+rotation*ramp((t-first+10*pivoting)/(last-first+15*pivoting))
            # Measured flat-foot bias varies with the actor's marker set.
            raw=self.at('fore'+tag,t)-.297
            effort=clamp((v-u).length/(1.27*self.scale),.38,1.)
            push=ramp((t-first+22)/32.)*(1-ramp((f-.185)/.585))
            heel=ramp((f-.52)/.45)*(1-ramp((t-last)/14.))
            pitch=(.66*push-.224*heel)*effort
            if not launch and not gather:
                pitch+=window*.34*(clamp(raw*.59,-.26,.765)*effort-pitch)
            elif launch:
                pitch*=.46*ramp((t-self.first)/19.)
            else:
                pitch*=.55
            bend=max(0,pitch)*(1.-ramp((f-.05)/.58))
            z=self.at('ankle'+tag,t)[2]
            lift=window*(.025+.025*clamp((z-.085)/.16,0.,1.))*(1.+.30*cos(pi*f))
            if launch or gather:lift=.043*window
            # Give the swinging boot clearance beside the stance ankle.
            clearance=.032+.047*pivoting+(.026 if gather else 0.)
            p+=yaw(heading)@V((s*clearance*window,0,0))
            break
        # The toe stays down as the shoe pivots on the metatarsals. At
        # heel strike the rear edge of the sole is the centre of rotation.
        ball=.152 if a.knight else .16
        end=.246 if a.knight else .257
        h=self.a.joints['Foot.'+tag].z
        heel=.077 if a.knight else .11
        q=angles(degrees(pitch))
        pivot=-ball if pitch>=0 else heel
        offset=V((0,pivot,0))+q@V((0,-pivot,h))
        # Round off the change from toe to heel while the foot is in
        # flight. A sharp minimum here makes the knee flick backwards.
        tip=ball*sin(pitch)+(end-ball)*sin(max(0,pitch-bend))
        rear=-heel*sin(pitch)
        clearance=.085*window
        arc=max(0.,clearance-abs(tip-rear))**2/max(1e-8,4*clearance)
        offset.z+=lift+(end-ball)*sin(max(0,pitch-bend))+arc
        return p+yaw(heading)@offset,yaw(heading)@q,angles(-degrees(bend))


    def sample(self,t,clock=0.):
        a=self.a
        idle=a.pose((clock%120)/120.)
        if t<=self.first or t>=self.end:return idle
        d={n:v.copy() for n,v in a.offset.items()}
        q={n:Q() for n in a.names}
        # Accelerate into the first support, and bring the trailing foot
        # underneath the hips on the way back into the waiting posture.
        start=t-self.first
        finish=self.end-t
        mix=ramp(start/67.)*ramp(finish/70.)
        weight=ramp(start/40.)*ramp(finish/56.)
        step=self.marks[1][0]-self.first
        center=self.position('hips',t)
        if start<step:
            f=start/step
            center.y=self.position('hips',self.marks[1][0]).y*f*f*(1.41-.41*f)
            center.x=center.x*ramp(f)-.054*self.lead*sin(f*pi)**2
        if t>=self.last-5:
            f=finish/(self.end-self.last+5)
            center.y=self.position('hips',self.last-5).y*f*f*(1.68-.68*f)
            center.x*=ramp(f)
        angle=wrap(self.at('facing',t)-self.base)
        if abs(angle)<pi/2:angle*=mix
        d['Root']=center
        q['Root']=world=yaw(angle)
        inv=world.inverted()
        def relative(key,lead=0.):
            return wrap(self.at(key,t+lead)-self.base-angle)*mix
        # Inertial anticipation comes from the shoulders and head tracks,
        # including the quick glances that happen well before either foot pivots.
        hip=relative('pelvis')
        chest=relative('shoulders')
        look=clamp(relative('look'),-.96,.96)
        tilt=-self.at('roll',t)*weight*.52
        lean=self.at('lean',t)
        pitch=clamp(-.54*lean[1]+(.087 if a.bent else .049),.006,.147)
        roll=clamp(lean[0]*.48,-.079,.079)
        lateral=-self.at('slope',t)*.68
        bend=.274 if a.bent else 0.
        body=d['Pelvis']
        body.y-=.013*mix
        body.x+=(.038 if a.bent else .0)*mix
        h=self.at('hips',t)[2]-self.rest_height
        body.z+=clamp(-.008+.86*h,-.065,-.006)*weight
        hips=q['Pelvis']=Euler((.008*mix,tilt,hip)).to_quaternion()
        limbs={}
        for s,end in SIDES:
            p,orientation,bend_toe=self.foot(s,t)
            ankle=inv@(p-center)
            limbs[end]=ankle,inv@orientation,bend_toe
            pivot=hips@d['Thigh'+end]
            diff=body+pivot-ankle
            reach=d['Shin'+end].length+d['Foot'+end].length-.006*weight
            limit=ankle.z-pivot.z+sqrt(max(0.,reach**2-diff.x**2-diff.y**2))
            soft=.018*weight
            body.z=min(body.z,limit)-max(0.,soft-abs(limit-body.z))**2/(4*soft)
        if self.heights is not None:
            height=np.interp(t,self.times,self.heights)
            body.z+=min(0.,height-body.z)*ramp(min(start,finish)/17.)
        middle=Euler((pitch*.68,roll+bend*.51,(chest+hip)*.5)).to_quaternion()
        upper=Euler((pitch,lateral+roll*.4+bend,chest)).to_quaternion()
        nod=clamp((self.at('nod',t)-.60)*.35,-.097,.116)
        head=Euler((nod+.026,roll*.32+bend*.45,look*.81+chest*.19)).to_quaternion()
        q['Spine']=hips.inverted()@middle
        q['Chest']=middle.inverted()@upper
        q['Head']=upper.inverted()@head
        d['Chest'].z+=.0035*sin(2*pi*clock/120)
        for s,end in SIDES:
            foot,toe,bend_toe=limbs[end]
            pivot=body+hips@d['Thigh'+end]
            rest=d['Shin'+end]+d['Foot'+end]
            pole=(d['Shin'+end]-d['Shin'+end].project(rest)).normalized()
            pole=pole.lerp(V((s*.081,-1,0)).lerp(toe@V((s*.081,-1,0)),.48),weight)
            thigh,shin=hinge(d['Shin'+end],d['Foot'+end],foot-pivot,pole)
            q['Thigh'+end]=hips.inverted()@thigh
            q['Shin'+end]=thigh.inverted()@shin
            q['Foot'+end]=shin.inverted()@toe
            if not a.mage:q['Toe'+end]=bend_toe
            hem='Hem'+end
            flex=q['Thigh'+end].to_euler().x
            if a.mage:
                # A split front catches the advancing knee. The train has
                # its own ground-level pivot and lags behind the spine.
                d[hem]+=V((.0,.13*flex, a.hip-body.z+.009*mix))
                q[hem]=hips.inverted()@angles(6.5*flex,0,-s*flex)
            else:
                q[hem]=Q().slerp(q['Thigh'+end],.86 if a.man else .42)
                if a.man:d[hem].y-=.094*max(0.,-flex)
            # Measure upper arm and forearm separately. Retain the gesture
            # of the raised hands and let each free arm follow through.
            suffix=end[-1]
            shoulder=self.at('upper'+suffix,t)
            forearm=self.at('lower'+suffix,t)
            reach=self.at('upperOut'+suffix,t)
            # The captured hands were carried high. Let the weight of
            # the gauntlets and sleeves lengthen the pendulum.
            other=limbs['.R' if s>0 else '.L'][0]
            back=clamp((other.y-foot.y)/(.6*a.stride),-1.,1.)
            swing=clamp((shoulder-.254)*.66+.224*back,-.39,.49)
            wrist=clamp((forearm+.44)*.74+.151*back,-.44,.45)
            if a.knight or a.mage:
                strength=.43 if a.mage and s<0 else .87 if a.mage else 1.
                q['Arm'+end]=angles(degrees(swing)*strength,-s*(1.9+clamp(s*reach*20,-1.6,4.8)),s*1.3)
                q['Elbow'+end]=angles((-3.+degrees(wrist-swing)*.53)*strength)
                q['Hand'+end]=angles(degrees(wrist)*.19)
            elif a.bent and s<0:
                q['Arm'+end]=angles(7.+swing*11,-1,4)
                q['Elbow'+end]=angles(6.+wrist*16,0,2.)
            else:
                # Unfold the free hands from the sculpt's behind-back pose.
                # Aim the elbow away from the kirtle before swinging it.
                x=s*.27 if not a.bent else s*.54
                arm=d['Elbow'+end].rotation_difference(V((x,swing+.095,-1.)))
                lower=d['Hand'+end].rotation_difference(V((s*(.17 if a.bent else .06),-.31+wrist*.73,-1.)))
                fingers=V((-s*.07,-.14+wrist*.39,-1.))
                hand=V((-s*.16,.015,-.091)).rotation_difference(fingers)
                q['Arm'+end]=arm
                q['Elbow'+end]=arm.inverted()@lower
                q['Hand'+end]=lower.inverted()@hand
        if a.mage:
            trailing=wrap(self.at('facing',t-23)-self.at('facing',t))
            q['Train']=hips.inverted()@yaw(trailing*.6*mix)
            d['Train'].z+=a.hip-body.z+.013*mix
            d['Train'].y+=.026*mix
        # The arms start releasing as weight shifts onto the support leg.
        for k,(pos,rot) in zip(a.names,idle):
            if k.startswith(('Head','Chest','Spine','Arm','Elbow','Hand')):
                fade=ramp(start/76.)*ramp(finish/88.) if k.startswith(('Arm','Elbow','Hand')) else mix
                q[k]=rot.slerp(q[k],fade)
                d[k]=pos.lerp(d[k],fade)
        return [(d[k],q[k]) for k in a.names]

def performance(actor):
    if not hasattr(actor,'performance'):
        actor.performance=Performance(actor)
    return actor.performance

def cycle(actor,t):
    clip=performance(actor)
    first,last=clip.loop
    frame=clip.sample(first+(last-first)*t)
    frame[0]=V(),Q()
    # The two measured heel strikes are slightly different. Distribute
    # the mismatch over the blend window around the seam.
    if t>.77 or t<.23:
        alt=clip.sample(first+(last-first)*(t+1 if t<.23 else t-1))
        weight=.5*ramp(1-min(t,1.-t)/.23)
        for j in range(1,len(frame)):
            p,r=frame[j]
            frame[j]=p.lerp(alt[j][0],weight),r.slerp(alt[j][1],weight)
    return frame

def street(actor):
    clip=performance(actor)
    result=[]
    length=120*((clip.frames+clip.delay+161)//120)
    for i in range(length):
        t=clip.first+(clip.end-clip.first)*(i-clip.delay)/clip.frames
        result.append(clip.sample(t,i))
    check_feet(actor,result)
    return result

def check_feet(actor,frames):
    # Recompose the local joint transforms, including the root, rather
    # than testing the requested IK targets. This catches errors at turns,
    # the handoff to idle and the last-to-first sample of the loop.
    previous={}
    holds={end:0 for _,end in SIDES}
    clip=performance(actor)
    hips=[]
    for i,frame in enumerate(frames+frames[:1]):
        location,rotation={},{}
        for name,(d,q) in zip(actor.names,frame):
            parent=actor.parents[name]
            location[name]=location[parent]+rotation[parent]@d if parent else d
            rotation[name]=rotation[parent]@q if parent else q
        hips.append(location['Pelvis'])
        for _,end in SIDES:
            bone='Foot'+end
            p,q=location[bone],rotation[bone]
            flat=abs(q.to_matrix()[2][1])<.0001 and abs(p.z-actor.joints[bone].z)<.00005
            if flat and end in previous:
                assert (p-previous[end]).length<.0002,(actor.name,i,end,'sliding')
                if clip.delay<i<clip.delay+clip.frames:holds[end]+=1
            if flat:previous[end]=p
            else:previous.pop(end,None)
    assert min(holds.values())>clip.frames*.20,(actor.name,'missing contact',holds)
    # At 30 fps a sudden change of vertical speed shows up as a head
    # pop. Include the two transitions between rest and travel.
    vertical=np.array([p.z for p in hips])
    assert np.abs(np.diff(vertical,n=2)).max()<.014,(actor.name,'hip height discontinuity')



