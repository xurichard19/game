"""Wet-formed mask, smoked eyepieces and a broad wool hat for the Vale physician.

Dimensions are in metres. The shell has a continuous profile through the jaw,
cheek and bill, so that piping, ventilation holes and the brow follow one hide.
"""
from mathutils import Vector
import numpy as np
from numpy import sin, cos, pi, exp
from Pestilence import xyz, interpolate, arc, surface, falloff, ease


def build(d):
    # Bring the temple boards in close to the skull. The masked face is
    # 198 mm across. The upper edge of the spectacles sits under the brim.
    h = d.pivot('Physician mask', at=(.009,-.047,1.744), angles=(.024,-.075,.392))
    h.scale=(.888,.938,.931)
    h['Design'] = 'Wet-formed hide | silvered copper | smoke glass'
    dry = surface('Ivory hide', (.368,.309,.215), .568, scale=26., pores=965.,
                  depth=.00068, contrast=.31, patina=(.141,.09,.046),worn=(.453,.362,.241))
    welt = surface('Rolled vellum', (.262,.185,.105), .49, scale=62., depth=.00037)
    beeswax = surface('Waxed flax', (.52,.443,.315), .52, scale=82., contrast=.3)
    dab = surface('Needle holes', (.046,.022,.011), .67, scale=69.)
    silver = surface('Pewter wire', (.395,.369,.303), .345,.87, scale=96.,
                     contrast=.48, depth=.00014, patina=(.055,.064,.061))
    oxide = surface('Silver sulphide', (.117,.103,.082), .42,.78,scale=101.,
                    patina=(.016,.021,.022),depth=.00025)
    tie = surface('Cut black calf', (.016,.011,.008), .47, scale=74.,
                  depth=.00033, worn=(.036,.022,.013))
    felt = surface('Fulled black silk', (.0065,.006,.0065), .813, scale=26., pores=1130.,
                   sheen=.038, contrast=.64, depth=.0013, worn=(.016,.013,.01))
    felt.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.18
    soot = surface('Felt binding', (.013,.011,.010), .63,scale=160.,pores=960.)
    shade = surface('Eye socket', (.002,.0017,.0015), .88,scale=60.,depth=.00005)
    glass = surface('Lampblack glass', (.0012,.0022,.0026), .163,.39,scale=55.,
                    depth=.000002,contrast=.18)
    g = glass.node_tree.nodes.get('Principled BSDF')
    g.inputs['Coat Weight'].default_value = .23
    g.inputs['Specular IOR Level'].default_value = .28
    g.inputs['Coat Roughness'].default_value = .15

    # The hood is exposed below the jaw and behind the ear pieces.
    a = arc(128)[None,:]
    v = np.linspace(-.189,.128,74)[:,None]
    w,depth = interpolate([(-.189,.077,.076),(-.118,.084,.082),
                          (-.06,.097,.101),(.009,.099,.108),(.062,.096,.107),
                          (.102,.088,.093),(.128,.063,.072)],v)
    fold = (.0009+.0027*ease((-v-.02)/.06)) * (sin(11*a+12*v)+.39*cos(8*a+139*v+sin(a*4)))
    coif = xyz((w+fold)*sin(a),.017-(depth+fold)*cos(a),v+.002*sin(a*4+v*80))
    d.panel('Linen balaclava', coif, felt, h, caps=True)
    for s in [-1,1]:
        d.seam('Coif | bias',coif[4:,s*50],.00138,soot,h,False)
        d.stitches(coif[5:,s*51],soot,.00058,.005,h)

    # Cross-sections from the ears towards the point. Closing the cross
    # section below the cheeks makes the undercut of the bill and the chin.
    # Distance, half breadth, upper surface, lower surface, cheek bias.
    profile = [
        (-.013,.105,.093,-.081,.065),(.013,.106,.104,-.101,.07),
        (.049,.1015,.106,-.122,.081),(.079,.088,.098,-.125,.094),
        (.103,.069,.079,-.12,.13),(.119,.054,.052,-.105,.15),
        (.135,.045,.03,-.084,.121),(.159,.039,.012,-.066,.095),
        (.19,.032,-.002,-.062,.035),(.222,.025,-.021,-.071,.02),
        (.253,.018,-.046,-.086,.01),(.278,.012,-.078,-.104,0),
        (.29,.006,-.103,-.118,0),(.293,.002,-.116,-.12,0)]
    def socket(side):
        n=np.array([.472*side,-.872,.173])
        return np.array([.047*side,-.115,.033]), n/np.linalg.norm(n)

    def shell(t,theta):
        t,theta = np.broadcast_arrays(t,theta)
        w,top,low,bias = interpolate(profile,t)
        c,sn=cos(theta),sin(theta)
        # Darts keep a strong ridge on the bridge. The last strip folds under.
        crown = (c+.064*np.maximum(0,c)*(1-abs(sn))**3)/(1+.064*np.maximum(c,0))
        z = (low+top)*.5 + (top-low)*.5*crown
        x = w*sn*(1+bias*c+.045*sn*sn)
        stress = (.00067*sin(170*t+12*theta+.8*sin(9*theta))+
                  .00049*cos(87*t-24*theta))*falloff(t-.035,.064)
        # Compressed pleats where the wet hide was eased around the jaw
        # and stitched to the bill. Keep leather taut toward the end.
        stress+=.0007*falloff(t-.069,.05)*falloff(c+.46,.28)*sin(315*t+15*theta)
        stress+=.00058*falloff(t-.121,.027)*sin(33*theta+148*t)*falloff(c+.52,.25)
        x += stress*sn
        z += stress*c
        y=-t+.021*ease((t-.144)/.15)
        v=xyz(x,y,z)
        # Wet mould the hide into the lens seats. This keeps the lower hoop
        # clear of the bridge, where the surface is changing direction rapidly.
        for side in (-1,1):
            center,n=socket(side)
            offset=v-center
            height=np.sum(offset*n,axis=-1)
            radial=np.linalg.norm(offset-height[...,None]*n,axis=-1)
            local=ease((.048-radial)/.014)*ease((.035-abs(height))/.012)
            v-=((height+.0017)*local)[...,None]*n
            tension=falloff(radial-.039,.00134)*falloff(height,.024)
            v-=.00097*tension[...,None]*n
        return v

    def normal(t,a):
        tangent = shell(t+.00005,a)-shell(t-.00005,a)
        around = shell(t,a+.001)-shell(t,a-.001)
        n = np.cross(around,tangent)
        return -n/np.maximum(1.e-12,np.linalg.norm(n,axis=-1,keepdims=True))

    def on(t,a,lift=.0):
        return shell(t,a)+normal(t,a)*lift

    # The rim turns in at the temples, below the straps.
    dist = np.linspace(-.013,.293,197)[:,None]
    q = shell(dist,arc(176)[None,:])
    d.panel('Continuous moulded face',q,dry,h,caps=True,flip=True)
    d.seam('Bound cheek',q[1],.0027,welt,h)
    d.stitches(q[4],beeswax,.00074,.0047,h)

    def sew(name, points, width=.001, space=.005):
        # Each short span of thread emerges from a separate impression.
        length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
        n=max(2,round(length[-1]/space))
        s=np.arange(n)/n*length[-1]
        path=lambda x: np.array([np.interp(x,length,p) for p in points.T]).T
        d.cords(name+' | holes',np.stack([path(s),path(s+width*1.25)],axis=1),width,dab,h)
        d.cords(name+' | flax',np.stack([path(s+width),path(s+space*.77)],axis=1),width*.81,beeswax,h)

    t=np.linspace(.009,.292,171)
    d.seam('Chin | pressed channel',on(t,pi,.0003),.00192,dab,h,False)
    d.seam('Chin | welt',on(t,pi,.00148),.00156,welt,h,False)
    for side in (-1,1):
        a, = interpolate([(.009,1.81),(.067,1.775),(.093,1.747),(.127,1.72),
                          (.164,1.77),(.211,1.805),(.25,1.75),(.29,1.57),(.292,1.55)],t)
        p=side*a
        d.seam('Bill | crease',on(t,p,.0003),.0018,dab,h,False)
        d.seam('Bill | folded edge',on(t,p,.00136),.00128,welt,h,False)
        w=interpolate(profile,t)[0]
        gap=np.clip(.00375/w,.039,.36)
        sew('Saddle stitch',on(t,p-side*gap,.00034),.00082,.0044)
        sew('Underbill',on(t,pi+side*gap,.00038),.00079,.00465)
        # Paired stitches on the underside and a fine compressed ridge
        # where the curved bill has been folded and burnished.
        sew('Return stitch',on(t[:-10],(p+side*gap)[:-10],.00041),.00063,.0052)
        d.seam('Bevel | lower',on(t[:-10],(p+side*gap*1.78)[:-10],.00012),.00044,welt,h,False)
        # The needle pulls short radial crinkles out of the stitched seam.
        pleats=[]
        for i in range(9,len(t)-22,3):
            u=np.linspace(0,1,5)
            path=on(t[i]-.0014*u,p[i]-side*gap[i]*(1.+u*(.79+.41*sin(i))),.00006)
            pleats.append(np.column_stack((path,1.-.91*u)))
        d.cords('Seam | needle pull',pleats,.00037,welt,h,bevel=0)
        # Tension lines at the corners of the jaw.
        theta = np.linspace(1.9,pi-.08,90)
        dart = .019+.056*(theta-1.9)/(pi-1.9)
        d.seam('Jaw gusset',on(dart,theta*side,.00071),.00118,welt,h,False)
        sew('Gusset',on(dart+.0036,theta*side,.00031),.0007,.0048)

        def setting(name, pos, n):
            c=d.pivot(name,h,pos)
            c.rotation_euler=Vector(n).to_track_quat('Z','Y').to_euler()
            return c

        # Punched vents with dark, inset eyelets.
        for j, (pos,theta) in enumerate([(.036,1.38),(.049,1.46),(.062,1.54),
                                         (.041,1.23),(.055,1.31)]):
            theta*=side
            c=setting('Vent',shell(pos,theta),normal(pos,theta))
            r=.00415 if j<3 else .00335
            d.bead('Vent | shadow',(0,0,.00039),(r,r,.00101),shade,c,22)
            d.band('Vent | eyelet',.0012,r,r,.00086,oxide,c,n=28)
            d.band('Vent | lip',.00149,r-.00036,r-.00036,.00038,silver,c,n=28)
        for j,(z,off) in enumerate(((.046,.004),(-.029,0.))):
            # The two leather tapes disappear under the bound cheek.
            angle = side*np.linspace(1.377,pi+.035,96)[None,:]
            v = np.linspace(-1,1,6)[:,None]
            u = (angle*side-1.377)/(pi-1.377)
            q=xyz((.106-.002*u)*sin(angle),.017-.113*cos(angle),
                  z + .011*v + (.008-.022*j)*sin(u*pi)+off)
            d.panel('Nape strap',q,tie,h,False,thickness=.004,flip=side<0)
            d.stitches(q[1],soot,.00062,.005,h)
            d.stitches(q[-2],soot,.00062,.005,h)
            d.bead('Pivoting tab',(side*.108,.002,z+off),(.003,.022,.0127),tie,h)
            rivet=setting('Nape rivet',(side*.11,-.004,z+off),(side,0,0))
            d.band('Washer',.001,.0071,.0071,.00074,silver,rivet,n=32)
            d.seam('Pin slot',[(-.00185,-.00061,.0038),(.00185,.00061,.0038)],.00038,shade,rivet,False)
            d.bead('Temple anchor',(side*.111,-.004,z+off),(.002,.0061,.0061),oxide,h)
            d.bead('Temple pin',(side*.1128,-.004,z+off),(.0011,.0031,.0031),silver,h)

        # Flush, circular, lightly convex smoke glass. Inset silvered rings,
        # a dark gasket and a circle of hand-sunk rivets around each lens.
        c=setting('Spectacle',*socket(side))
        c.scale=(.889,.88,1.)
        def turn(name,rows,mat):
            d.loft(name,[(z,r,r,0,0) for z,r in rows],mat,c,80)
        turn('Gasket',[(-.036,.034),(-.022,.0415),(-.004,.04),(.0001,.039)],tie)
        turn('Oxidised bezel',[(-.009,.0385),(.0006,.0387),(.0029,.0378),(.0034,.031),
                               (.0053,.030),(.00549,.027)],oxide)
        for z,r,tube,mat in [(.002,.0384,.00099,silver),(.0038,.031,.00112,silver),
                            (.0049,.028,.00107,shade),(.005,.0265,.00075,silver)]:
            d.band('Turned seat',z,r,r,tube,mat,c,n=86)
        for angle in arc(26):
            d.bead('Pearl rivet',(.0348*sin(angle),.0348*cos(angle),.0033),
                   (.00161,.00161,.00118),silver,c,10)
        d.bead('Dark lens',(0,0,.0046),(.0265,.0265,.006),glass,c,74)
        for z,r in [(.0031,.0359),(.0034,.0336)]:
            d.band('Turning mark',z,r,r,.00034,shade,c,n=90)
        # Narrow saddle-stitched washers around each spectacle.
        theta=arc(92)
        stitch=xyz(.0433*sin(theta),.0433*cos(theta),-.0013)
        d.stitches(stitch,welt,.00064,.0045,c)

    hat(d,h,tie,silver,oxide,felt,soot)
    return h


def hat(d,h,leather,silver,oxide,felt,soot):
    frame=d.pivot('Broad hat',h,(0,.006,.095),(.017,-.033,-.049))
    a=arc(240)[None,:]
    v=np.linspace(0,1,46)[:,None]
    r=.078+.146*v
    r=r+(.0041*sin(4*a-.6)+.002*cos(7*a-.38)+.0015*cos(10*a-.34))*v**2
    k=v**1.78
    # The left crown of the brim has been rubbed upwards from handling.
    z=-.012*v+.00084*sin(6*a+1.2*v)
    z+=k*(-.014*cos(2*a-.35)+.013*cos(3*a-.68)+.013*sin(a)+.0039*sin(5*a-1))
    z+=.007*v**8*(.83+.38*cos(6*a+.85))
    z-=.008*falloff(cos(a-.75)-.98,.19)*v**3
    brim=xyz(r*sin(a),-r*cos(a)*.95,z)
    d.panel('Floppy brim',brim,felt,frame,thickness=.0055,flip=True)
    d.seam('Brim | edge cord',brim[-1]-(0,0,.0025),.00335,soot,frame)
    d.stitches(brim[-2],soot,.00079,.0049,frame)
    d.stitches(brim[-2]-(0,0,.00535),soot,.0008,.0048,frame)
    d.seam('Brim | inner binding',brim[-3],.00081,soot,frame)
    d.stitches(brim[-4],soot,.00063,.0047,frame)

    # Curved block with a pinched, shallow concavity along the crown.
    t=np.linspace(0,1,78)[:,None]
    w,y,z=interpolate([(0,.112,.123,-.012),(.15,.109,.119,.024),
                        (.42,.105,.113,.072),(.59,.098,.106,.097),
                        (.71,.085,.093,.109),(.79,.068,.079,.115),
                        (.89,.045,.055,.112),(1.,.004,.005,.106)],t)
    dent = (-.008*falloff(cos(a)-.606,.249)*falloff(t-.53,.17)+
            .0013*sin(6*a-3*t)+.0019*sin(4*a+11*t)+.00071*sin(11*a+sin(a*3)+9*t))*sin(pi*t)
    q=xyz((w+dent)*sin(a)+.008*t,-(y+dent)*cos(a)+.003*t,
          z+.0034*sin(4*a-1.2)*sin(pi*t)+.0045*cos(a-2.3)*sin(pi*t)
          -.003*falloff(t-.76,.09)*falloff(sin(a+.11),.43))
    d.panel('Felt crown',q,felt,frame,caps=True)
    v=np.linspace(0,1,10)[:,None]
    q=xyz((.114-.0018*v)*sin(a),-(.126-.004*v)*cos(a),
          -.003+.029*v+.0038*sin(2*a+.88)+.003*sin(a*3+.3))
    d.panel('Headband | waxed calf',q,leather,frame,thickness=.003)
    for i,j in ((0,1),(-1,-2)):
        d.seam('Headband | rolled edge',q[i],.00132,soot,frame)
        d.stitches(q[j],soot,.00053,.0049,frame)
    # A small tongue and double bar buckle ride at the left temple.
    a=-.985
    c=d.pivot('Headband clasp',frame,(.115*sin(a),-.125*cos(a),.010),(0,0,a))
    t=arc(60)
    f=lambda k:np.sign(k)*abs(k)**.42
    d.seam('Pewter buckle',xyz(.022*f(sin(t)),0,.014*f(cos(t))),.00188,oxide,c)
    d.seam('Buckle | face',xyz(.022*f(sin(t)),-.00158,.014*f(cos(t))),.00048,silver,c)
    d.seam('Crossbar',[(0,0,-.0155),(0,0,.0155)],.00137,silver,c,False)
    d.seam('Tongue',[(0,0,0),(.003,-.002,0),(.021,-.002,0),(.024,0,0)],.00127,silver,c,False)
    # The loose end of the band passes through a keeper and lies against
    # the crown. It retains turned edges, a point and five worn eyelets.
    u=np.linspace(0,1,66)[None,:]
    v=np.linspace(-1.,1.,11)[:,None]
    angle=a+.025+.91*u-.09*abs(v)**1.7*ease((u-.85)/.15)
    roll=.0022*sin(pi*u)+.0015*ease((u-.86)/.14)
    tail=xyz((.115+roll)*sin(angle),-(.126+roll)*cos(angle),
             .011+.011*v+.003*sin(angle*2+.83))
    d.panel('Band | tongue',tail,leather,frame,loop=False,thickness=.00186)
    for row in (tail[1],tail[-2]):
        d.stitches(row,soot,.00054,.0041,frame)
    for i in range(5):
        p=tail[5,27+7*i]
        d.bead('Punched eyelet',p,.00187,oxide,frame,n=12)
        d.bead('Punch',p+(0,-.00145,0),.00121,soot,frame,n=12)
    keeper=tail[:,17:23]+np.array([-.0025,-.0033,0])
    keeper[:,:,2]+=.0046*v
    d.panel('Keeper',keeper,leather,frame,loop=False,thickness=.0047)
    d.stitches(keeper[:,1],soot,.00061,.0038,frame)
