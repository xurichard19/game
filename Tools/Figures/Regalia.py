"""Steel, logwood and pitch. Additional sculptures for Greywater Vale."""
from math import sin,cos,exp,pi
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import Effigies as e
from Effigies import c,b,V,np,study,grid,sc,mesh,out,clip
from Atelier import steel,edge,iron,leather,brass,mail,cloth,oxblood,purple,plum,brocade,surface

def dark(name,color):
    m=b.data.materials.new(name);m.diffuse_color=(*color,1)
    t=m.node_tree;p=t.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Specular IOR Level'].default_value=.027
    p.inputs['Roughness'].default_value=1
    return m
void=dark('Absolute shadow',(.00092,.00056,.0012))
trim=surface('Dull gilding',(.32,.169,.059),.44,.78)
def plate(name,rows,material,parent,closed=True,thick=.002,bevel=.00086):
    o=grid(name,rows,material,parent,sub=0,closed=closed)
    mod=o.modifiers.new('Gauge','SOLIDIFY');mod.thickness=thick
    mod=o.modifiers.new('Beaten edge','BEVEL');mod.width=bevel;mod.segments=3
    mod.limit_method='ANGLE';mod.angle_limit=.46
    return o
def pivot(name,z):
    o=b.data.objects.new(name,None);c.col.objects.link(o);o.parent=c.base;o.location.z=z
    return o
def small(name,p,r,m,parent,rot=None):
    o=c.ball(name,p,r,m,parent)
    if rot:o.rotation_euler=rot
    return o
def helm():
    # A low brow with a narrow sight, a high comb forged into the skull,
    # and a flared tail of three overlapping lames.
    h=pivot('Visored sallet',1.721)
    h.rotation_euler=(.066,-.012,-.086)
    def line(name,pts,r,m=edge):
        return c.lines(name,[pts],r,m,h)
    def stud(pt,rad=.0044,m=brass):
        small('Rivet',pt,(rad,rad,rad),m,h)
    def loft(name,keys,m,base=False):
        rings=[]
        for z,w,d,y in study.smooth(keys,6):
            row=[]
            for a in np.arange(161)*2*pi/160:
                bend=clip((z+.025)*11)
                ch=exp(-(sin(a)/.098)**2)
                x=w*sin(a)
                dz=(-.044*clip(-cos(a))**1.7-.012*abs(sin(a)))*(1-bend)
                if not base:dz=0
                row.append((x,y-d*cos(a),z+dz+(.009*ch*bend if base else 0)))
            rings.append(row)
        plate(name,[r[:-1] for r in rings],m,h)
        return rings
    # The deep black lining masks the inner shell from every eye angle.
    small('Padded lining',(0,-.012,-.018),(.106,.125,.132),void,h)
    from Harness import _mail_fall
    camail=loft('Laced camail',[(-.178,.106,.104,0),(-.143,.104,.11,-.002),(-.088,.095,.118,-.01),(-.061,.092,.11,-.012)],iron)
    _mail_fall([camail[i][:-1:2] for i in (1,4,7,10)],h)
    _mail_fall([camail[i][:-1:2] for i in (10,12,14,16)],h)
    rings=loft('Skull',[ (.026,.119,.146,-.002),(.048,.117,.143,-.003),(.086,.104,.126,-.001),(.116,.078,.095,.005),(.137,.043,.054,.008),(.143,.0001,.001,.011)],steel,True)
    line('Brow edge',rings[0],.0021)
    comb=[(0,r[0][1],r[0][2]) for r in rings]+[(0,r[80][1],r[80][2]) for r in rings[::-1]]
    line('Crest seam',comb,.0018,edge)
    for s in [-1,1]:
        for i in range(3):
            a=(i+1)*2*s
            p=[r[a] for r in rings[:-5]]
            line('Engraved channel',p,.00058,iron if i%2==0 else edge)
    for i in range(3):
        rows=[]
        for t in np.linspace(0,1,8):
            row=[]
            for a in np.linspace(1.02,2*pi-1.02,106):
                f=max(0,-cos(a))
                row.append(((.119+.002*i+.006*(1-t))*sin(a),-.004-(.15+(.018*i+.013*(1-t))*f)*cos(a),
                            .006-.03*i+.036*t-.024*f))
            rows.append(row)
        plate('Neck guard',rows,steel,h,False)
        line('Return',rows[0],.0016)
        for j in (8,26,-27,-9):stud(rows[3][j],.0034)
    # Two distinct plates under the brow, each raised towards the medial ridge.
    def lower(a,t):
        f=cos(a)
        w=.104+.019*t
        sn=sin(a)
        keel=(1-abs(sn))**2
        y=-(.134+.019*t)*f-.023*keel-.019*keel*sin(t*pi)+.006*t
        z=-.136+(.14+.013*f)*t+.035*sn*sn*(1-t)-.008*keel*t
        return (w*sn,y,z)
    rows=[[lower(a,t) for a in np.linspace(-1.61,1.61,151)] for t in np.linspace(0,1,55)]
    plate('Bellows visor',rows,steel,h,False)
    for j in (0,-1):line('Rolled edge',rows[j],.0022)
    line('Median ridge',[r[75] for r in rows],.00152)
    for s in [-1,1]:
        side=[s*a for a in np.linspace(.006,1.57,90)]
        line('Recessed line',[lower(a,.94) for a in side],.00081,iron)
        line('Bead',[lower(a,.914) for a in side],.00064,edge)
        for t in (.091,.112):line('Bead',[lower(a,t) for a in side],.00075,brass if t<.1 else iron)
        for a in (.13,.54,.94,1.361):stud(lower(a*s,.169),.0033)
        for j in range(5):
            for i in range(8-j//2):
                a=s*(.147+.104*i+.052*(j%2))
                t=.819-.106*j-.024*i
                x,y,z=lower(a,t)
                # Recessed vent seat, rolled bevel lip and dark centre.
                pos=V((x,y,z))
                u=V(lower(a+.0001,t))-pos;u.normalize()
                v=V(lower(a,t+.0001))-pos;v.normalize()
                n=u.cross(v).normalized();v=n.cross(u)
                rr=.0041 if j<4 else .00355
                rings=[[pos+rr*f*(u*cos(k)+v*sin(k))+n*height for k in np.arange(20)*pi/10]
                       for f,height in ((1.19,-.00023),(1.06,.00048),(.94,.0006),(.81,.00038))]
                grid('Vent bevel',rings,edge,h,sub=0)
                grid('Piercing',[rings[-1],[pos+n*.00035+.00002*(u*cos(k)+v*sin(k)) for k in np.arange(20)*pi/10]],void,h,sub=0)
        for i,rad in enumerate((.025,.021,.016,.012,.007)):
            small('Visor hinge',(s*(.122+.003*i),-.006,.016),( .004,rad,rad),[iron,steel,brass,iron,edge][i],h)
        for a in np.linspace(0,2*pi,9)[:-1]:
            stud((s*.13,-.006+.018*cos(a),.016+.018*sin(a)),.0017,edge)
    rows=[]
    for t in np.linspace(0,1,17):
        row=[]
        for a in np.linspace(-1.57,1.57,141):
            f=cos(a);sn=sin(a)
            row.append(((.126-.006*t)*sn,-(.158-.012*t)*f-.013*(1-abs(sn))**2,
                        .017+.012*f-.006*(1-abs(sn))**2+.036*t))
        rows.append(row)
    plate('Upper visor',rows,steel,h,False)
    line('Sight',rows[0],.0017)
    line('Welt',rows[-1],.0014,brass)
    line('Line',rows[-4],.00065,iron)
    for j in range(9,135,11):stud(rows[9][j],.0025)
    plate('Nasal bridge',[[(-w,y,z),(0,y-.002,z),(w,y,z)] for w,y,z in [(.004,-.17,.006),(.003,-.17,.024),(.009,-.167,.044)]],steel,h,False)
    # Dark vault behind the eye opening.
    plate('Sight shadow',[[((.113)*sin(a),-.14*cos(a),z) for a in np.linspace(-1.57,1.57,97)] for z in [-.006,.044]],void,h,False)
    for s in (-1,1):
        for j in range(7):
            a=s*(1.06+j*.066)
            stud(lower(a,.29),.0026,edge)


def hood():
    # Sewn crown to turned opening, cut a little longer on the reaching side.
    from Magus import _piece
    a=np.linspace(-pi,pi,304,endpoint=False)
    s=np.sin(a);q=np.cos(a);top=np.maximum(0,q);bottom=np.maximum(0,-q)
    # y, centre, half span, height, envelope of hanging folds
    sections=[(.129,1.712,.002,.006,0),(.117,1.714,.055,.072,.12),
              (.086,1.711,.108,.139,.37),(.036,1.707,.133,.166,.54),
              (-.029,1.701,.15,.189,.69),(-.094,1.696,.154,.2,.79),
              (-.154,1.69,.15,.196,.9),(-.191,1.686,.144,.19,.976),
              (-.211,1.685,.142,.189,1),(-.219,1.686,.14,.186,1),
              (-.222,1.687,.135,.179,1),(-.215,1.687,.128,.172,.986),
              (-.19,1.688,.127,.168,.924),(-.158,1.691,.123,.161,.85),
              (-.12,1.693,.104,.137,.57),(-.069,1.691,.069,.083,.14)]
    def point(row):
        y,z,w,h,t=row
        drape=12*a+2.3*np.sin(3*a+3*t)+.66*np.sin(7*a-5*t)+4.3*t
        fluting=np.sin(drape)+.278*np.cos(2*drape+.6)+.36*np.cos(23*a+3*t)
        f=t*(.0046*fluting+.0039*np.sin(5*a-12*t)+.0049*np.sin(6*a-2*t))
        f*=(1-.61*top)*(1-.68*t**6)
        f+=.0062*np.exp(-((t-.71)/.26)**2)*np.sin(29*t+2.7*np.sin(3*a+2*t)+3*a)
        f+=t*.008*bottom*np.sin(23*t+np.sin(4*a)*4)
        # A canted tip projects over the brow. Broad pleats collapse at the clavicles.
        x=(w+f)*s*(1-.225*top+.178*bottom)-.018*t*top**4
        yy=y+t*(-.079*top**2+.034*bottom**2+.009*np.sin(4*a-1.12)+.004*np.sin(9*a+4*t))
        zz=z+(h+f)*q+t*(.02*top**15+.009*s-.017*bottom**3+.009*np.sin(3*a+1.2)*bottom)
        return np.column_stack((.91*x,yy-.016*t,1.674+(zz-1.69)*.941))
    rows=np.array([point(row) for row in study.smooth(sections,8)])
    # XZ rings are viewed along -Y. Flip them to turn the normals outside.
    def shell(name,p,mat,gauge=.0028):
        return _piece(name,p[:,::-1].copy(),mat,gauge=gauge)
    shell('Hood | double thickness',rows[:86],purple)
    shell('Velvet lining',rows[85:],plum)
    # A deep blind recess instead of a face or an eye shader.
    end=rows[104]
    back=np.array([end*(1-t)+np.array([0,-.071,1.687])*t for t in np.linspace(0,.99,15)])
    shell('Darkness under the hood',back,void,0)
    c.ball('Veil behind the cowl',(0,-.045,1.685),(.095,.062,.142),void)
    def ring(name,A,radius,mat):
        c.lines(name,[np.concatenate((A,A[:2]),axis=0)],radius,mat)
    def advance(p,off):
        n=np.cross(np.gradient(p,axis=0),np.roll(p,-1,axis=1)-np.roll(p,1,axis=1))
        n/=np.linalg.norm(n,axis=2,keepdims=True)
        return p+off*n
    band=advance(rows[56:76],.00155)
    shell('Hood | face band',band,brocade,.0013)
    outer=advance(band,.00136)
    for k in [0,2,17,19]:
        ring('Piping',outer[k],.00074,trim if k in [2,17] else plum)
    # Two intertwined, individually sewn waves around the arch.
    emb=[]
    for d in [-1,1]:
        path=[]
        for j in range(len(a)+2):
            k=9.5+5.85*d*sin(38*a[j%len(a)])
            p=int(k);u=k-p
            path.append(outer[p,j%len(a)]*(1-u)+outer[p+1,j%len(a)]*u)
        emb.append(path)
    c.lines('Braid',emb,.00061,trim)
    c.lines('Needlework',[[outer[4,i],outer[5,i+1]] for i in range(0,len(a)-1,2)],.00041,brocade)
    ring('Turn of the lining',rows[82],.00174,plum)
    ridge=advance(rows[3:57],.0009)
    c.lines('Felled seam',[ridge[:,151],ridge[:,153]],.0011,brocade)
    # Overlapping folds of mourning gauze just inside the hood.
    muslin=surface('Ash shroud',(.011,.006,.013),.93,0,.12)
    for j in range(3):
        arc=np.linspace(-1.39,1.39,120)
        p=[]
        for t in np.linspace(0,1,28):
            f=np.cos(arc)
            z=1.536+.042*j+t*.062+.035*np.sin(arc)*(-1)**j+.022*(1-f)
            d=.093+.019*np.sin(2.9*t+.46*np.sin(arc*5))-.016*j+.005*np.cos(9*t+arc*5)
            p.append(np.column_stack((.137*np.sin(arc),-.101-d*f,z)))
        _piece('Shroud | diagonal fold',p,muslin,False)
    # A loose wrap gathering the lower hood into the mantle.
    r=[]
    for j,(w,d,y,z,drop) in enumerate(study.smooth([
            (.244,.205,-.048,1.545,.185),(.238,.217,-.055,1.554,.182),
            (.212,.205,-.06,1.565,.143),(.211,.201,-.067,1.575,.118),
            (.185,.185,-.073,1.581,.078),(.161,.169,-.075,1.597,.022),
            (.118,.125,-.076,1.607,.014)],13)):
        t=j/78
        v=7.4*pi*t+2.6*np.sin(2*a+1.4*t)+4*a
        g=.013*np.sin(v)+.0044*np.sin(2*v+.025)+.005*np.sin(12*a+7*t)
        z=z-drop*top**2+.022*np.sin(a+.8*t)+.008*np.cos(7*a+10*t)+.02*s*s
        r.append(np.column_stack(((w+g)*s,y-(d+g)*q,z)))
    _piece('Bias wrap',r,plum)
    ring('Worn welt',r[0],.0026,brocade)
    ring('Remnant of gilt',r[2],.00085,trim)


def relics():
    skin=surface('Ash and parchment',(.168,.12,.079),.74,0,bump=.00128)
    nails=surface('Horn',(.068,.044,.025),.395,.021,bump=.00037)
    linen=surface('Rotten flax',(.127,.084,.048),.89,0,.19,bump=.00072)
    v,g=c.form(True)
    def unit(x):return x/np.linalg.norm(x)
    def frame(f,p,s):
        f=unit(f);a=unit(np.cross(p,f))*s
        return np.stack([a,f,np.cross(f,a)*s],axis=1)
    for s in (-1,1):
        reaching=s<0
        wrist=V((-.26,-.308,1.269) if reaching else (.32,-.16,.925))
        elbow=V((s*.285,0,1.165))
        fore=(wrist-elbow).normalized()
        forward=(-.54,-.69,.54) if reaching else (.103,-.416,-.94)
        palm=(.42,-.13,.97) if reaching else (-.79,-.59,.11)
        pose=frame(np.array(forward),np.array(palm),s)
        def joint(k):
            return v[np.unique(g['joint-'+('l-' if s==1 else 'r-')+k])].mean(0)
        start=joint('hand')
        joints=np.array([[joint(f'finger-{i}-{j}')-start for j in range(1,5)] for i in range(1,6)])
        along=unit(joints[1:,0].mean(0))
        axes=frame(along,s*np.cross(along,joints[1,0]-joints[4,0]),s)
        joints=joints@axes
        a=(v-start)@axes
        x,y,z=a.T
        mask=(y>-.052)&(y<.23)&(abs(z)<.083)&(abs(x)<.105)&(v[:,0]*s>.32)
        ids=np.where(mask)[0];pts=a[ids]
        bones=[];deformed=[];influence=[]
        # Match the three phalanges to new joint angles, leaving the pads
        # over the joints fuller than the intervening bone shafts.
        for i,Q in enumerate(joints):
            P=[Q[0]*[1.,1.,.8]]
            for j in range(3):
                old=Q[j+1]-Q[j]
                segment=unit(old)
                if i==0:
                    new=unit(segment+[.012,.09,-.01])
                else:
                    angles=([-.07,.51,1.29],[-.19,.59,1.46],[-.25,.85,1.71],
                            [.16,1.09,1.82])[i-1] if reaching else (
                            [.05,.64,1.17],[.12,.81,1.38],[.21,1.07,1.49],[.37,1.25,1.65])[i-1]
                    t=angles[j]
                    new=unit(np.array([(.185 if reaching else .12)*(2.42-i),cos(t),sin(t)]))
                length=np.linalg.norm(old)
                P.append(P[-1]+length*(1.114 if i else 1.06)*new)
                r=pts-Q[j]
                w=np.clip(r@segment/length,0,1)
                to_surface=r-w[:,None]*old
                dist=np.linalg.norm(to_surface,axis=1)
                R=np.array(V(segment).rotation_difference(V(new)).to_matrix())
                rad=.878-.228*np.sin(pi*w)**1.5
                if j==2:rad-=.12*w
                deformed.append(P[-2]+w[:,None]*(P[-1]-P[-2])+(to_surface@R.T)*rad[:,None])
                influence.append(np.exp(-dist*535.))
            bones.append(P)
        weights=np.array(influence)
        weights/=np.maximum(1.e-30,weights.sum(axis=0))
        flex=(weights[:,:,None]*np.array(deformed)).sum(axis=0)
        dry=pts.copy();x,y,z=pts.T
        dry[:,2]*=.805
        u=np.clip((y-.073)*42,0,1)
        u=np.maximum(u,np.clip((x-.033)*43,0,1)*np.clip((y-.024)*37,0,1))
        # Taut tendons radiating from the wrist to each metacarpal.
        for Q in joints[1:]:
            dx=x-Q[0,0]*(.24+.76*y/.1)
            dry[:,2]-=.0041*np.exp(-(dx/.0043)**2)*np.clip(-z/.007,0,1)*np.clip((y+.02)/.044,0,1)
        dry[:,2]+=.0023*np.sin(620*x+32*y)*np.sin(67*y)
        a[ids]=dry+u[:,None]*(flex-dry)
        a[ids[:,None],(0,2)]*=(1-.79*np.clip((-y-.007)/.046,0,1))[:,None]
        def to_world(p):return np.array(p)@pose.T+np.array(wrist)
        hand,idx=c.part('Invocation' if reaching else 'Withered hand',to_world(a),g,mask,skin,sub=2)
        texture=b.data.textures.new('Dry fissures','CLOUDS')
        texture.noise_scale=.0054
        texture.noise_depth=2
        mod=hand.modifiers.new('Desiccation','DISPLACE')
        mod.texture=texture;mod.strength=.0022
        # Split, tapered nail beds fitted to the curled terminal bones.
        for i,P in enumerate(bones):
            base=P[-1]
            axis=unit(base-P[-2])
            side=unit(np.cross(axis,[-1,0,0] if i==0 else [0,-axis[2],axis[1]]))
            n=unit(np.cross(axis,side))
            rows=[]
            for t in np.linspace(0,1,19):
                row=[]
                for u in np.linspace(-1,1,13):
                    width=(.0061 if i==0 else .0046)*(.92+.11*sin(t*pi)-.57*t**3)
                    length=-.015+.024*t+.0011*u*u*(1-2*t)+.0004*sin(6*u+4*i)*t**4
                    height=(.0066 if i==0 else .0046)+.001*sin(t*pi)-.0022*u*u-.004*t**4-.004*(1-t)**6
                    row.append(to_world(base+axis*length+n*height+side*(width*u)))
                rows.append(row)
            plate('Broken nail',rows,nails,c.base,False,.00086,.00021)
        # Pair of narrow bones taper to a cinched wrist.
        U=fore.cross(V((0.,1.,.35))).normalized()
        W=fore.cross(U)
        def arm(t,angle,extra=0):
            z=-.206+t*.22
            r=.025+.02*(1-t)**1.43+.0024*exp(-((t-.873)/.035)**2)
            r*=1-.63*clip((t-.919)/.081)
            r+=extra+.0014*sin(6*angle+.64*t)+.0014*sin(13*angle+2*t)+.00038*sin(189*t+5*angle)
            return wrist+fore*float(z)+(U*cos(angle)+W*sin(angle)*.89)*float(r)
        grid('Exposed sinews',[[arm(t,a) for a in np.arange(108)*pi/54] for t in np.linspace(0,1,100)],skin)
        for k in range(7):
            def wrap(t,a):
                return arm(.349+k*.075+t*.102+.028*sin(a+k*2)+.011*sin(3*a+2*k),a,
                           .0022+.003*sin(pi*t)+.0014*cos(a*5+k)+.00093*cos(13*a+t*5))
            rows=[[wrap(t,a) for a in np.arange(120)*pi/60] for t in np.linspace(0,1,15)]
            o=grid('Funerary linen',rows,linen)
            o.modifiers.new('Binding','SOLIDIFY').thickness=.0014
            c.lines('Raw selvedge',[rows[-1]+rows[-1][:2]],.00088,linen)


def favour():
    from Magus import _piece,_fray
    # A scrap of madder wool tucked below one pauldron.
    a=np.arange(154)*pi/77
    rows=[]
    for t in np.linspace(0,1,34):
        z=1.273+.046*t-.013*np.sin(a+.7)+.004*np.sin(3*a+3*t)
        fold=.0026*np.sin(15*t+2*np.cos(4*a)+a)+.0011*np.cos(31*t+3*a)
        x=.279-.269*(z-1.28)+(.080+fold)*np.sin(a)
        y=-.008+.12*(z-1.28)-(.086+fold)*np.cos(a)
        rows.append(np.stack([x,y,z],axis=1))
    _piece('Madder | favour',rows,oxblood)
    for i in [0,-1]:
        c.lines('Madder | rolled selvage',[list(rows[i])+list(rows[i][:2])],.00124,oxblood)
    c.ball('Madder | knot',(.352,-.014,1.282),(.025,.029,.022),oxblood)
    for j in range(2):
        rows=[]
        for t in np.linspace(0,1,88):
            row=[]
            for u in np.linspace(-1,1,28):
                w=(.021-.006*j)*(.48+.52*clip(t*12))
                phase=3.6*u+6*t+2*j
                x=.353+(.081-.014*j)*(1-exp(-t*9))+.011*sin(8*t+2*j)+u*w*.63
                y=-.018+(.012+.119*j)*t+.017*sin(7*t+j*1.3)+u*w+.008*sin(phase)
                z=1.287-(.292-.084*j)*t+t**9*(.017*u+.0043*sin(9*u)+.0021*cos(19*u))
                row.append((x+.006*sin(phase),y,z))
            rows.append(row)
        _piece('Madder | tail',rows,oxblood,False,.001)
        _fray(np.array(rows[-1]),oxblood,j+22,.012)
        for i in [1,-2]:
            c.lines('Madder | hem',[[row[i] for row in rows]],.00085,oxblood)

def rumple():
    # A shared spatial warp keeps embroidered borders and hanging threads
    # registered to the fabric. Preserve the contact area along the floor.
    def warp(p):
        x,y,z=p.T
        f=.64*np.clip(z*9,0,1)
        k=142*z+2.7*np.sin(31*x+15*y)+1.6*np.sin(46*y-1.9)
        w=154*x+2*np.sin(34*y-28*z)+2.4*np.sin(26*z)
        p[:,0]+=f*(.00168*np.sin(k+32*y)+.00053*np.sin(266*y+2*w))
        p[:,1]+=f*(.00183*np.cos(k+41*x)+.00074*np.sin(2.2*w+5*y))
        p[:,2]+=f*(.0019*np.sin(w+33*y)+.00062*np.cos(k+w))
        return p
    for ob in c.col.objects:
        if ob.type=='MESH':
            if ob.location.length>.0001:continue
            vs=ob.data.vertices
            p=np.empty(len(vs)*3,np.float32)
            vs.foreach_get('co',p)
            vs.foreach_set('co',warp(p.reshape((-1,3))).ravel())
            ob.data.update()
        elif ob.type=='CURVE':
            pts=[v for spl in ob.data.splines for v in spl.points]
            q=warp(np.asarray([v.co[:3] for v in pts]))
            for v,p in zip(pts,q):v.co=(*p,1)

def study_lighting(draft):
    cam=e.studio(draft)
    sc.world.color=(.062,.073,.093)
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.use_persistent_data=True
    sc.cycles.samples=4 if draft else 24
    sc.cycles.max_bounces=6
    for obj in list(sc.objects):
        if obj.type=='LIGHT':b.data.objects.remove(obj,do_unlink=True)
    def source(name,where,watts,width,height,colour,subject):
        c.light(where,watts,width,colour)
        light=b.context.object;light.name=name;c.aim(light,subject)
        light.data.shape='RECTANGLE'
        light.data.size_y=height
    source('Vault',(-2.12,-2.7,3.82),201,1.62,2.25,(1,.858,.706),(0,0,1.26))
    source('Lancet',(2.5,-1.2,2.56),95,.59,2.68,(.696,.79,1),(.35,0,1.32))
    source('West edge',(-1.82,1.14,2.8),159,.71,2.01,(.64,.79,1),(-.5,0,1.36))
    source('East edge',(1.58,.834,2.48),88,.63,1.71,(1,.745,.554),(.5,0,1.324))
    source('Bounce',(-.04,-2.61,.74),21,1.42,.61,(.776,.854,1),(0,0,1.03))
    source('To cyclorama',(0,1.,1.),45,2.,1.3,(.636,.721,.83),(0,3.3,1.3))
    return cam

def build(draft):
    from Harness import harness
    from Sollerets import limbs
    from Magus import vesture
    c.start('I   Knight',-.51)
    harness();limbs();helm();favour()
    c.base.rotation_euler.z=.154
    c.start('II   Sorcerer',.51)
    vesture();hood();rumple();relics()
    c.base.rotation_euler.z=-.125
    for o in list(sc.objects):
        if o.type=='CURVE' and o.data.bevel_depth<=.0012:
            o.data.bevel_resolution=1;o.data.resolution_u=2
    cam=study_lighting(draft)
    shots=[]
    def camera(name,where,target,lens,px,h):
        o=cam if not shots else cam.copy()
        if shots:
            o.data=cam.data.copy()
            sc.collection.objects.link(o)
        o.name=name;o.data.name=name
        e.point_camera(o,where,target,1)
        o.data.type='PERSP';o.data.lens=lens
        shots.append((o,px,h))
    camera('Regalia',(.032,-6.42,1.38),(.004,-.02,.954),97,2080,1920)
    camera('Knight',(.625,-2.23,1.592),(-.51,-.02,1.411),82,1344,1512)
    camera('Sorcerer',(-.374,-2.34,1.613),(.436,-.071,1.387),76,1344,1512)
    sc.camera=cam
    sc.render.resolution_x=shots[0][1];sc.render.resolution_y=shots[0][2]
    sc.render.filepath='//Regalia.png'
    b.ops.object.select_all(action='DESELECT')
    for screen in b.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active;sp.region_3d.view_perspective='CAMERA'
                sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL'
                sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH'
                sp.clip_start=.004
    if not draft:b.ops.wm.save_as_mainfile(filepath=str(out/'Regalia.blend'),compress=True)
    folder=Path.cwd()/'Saved' if draft else out
    for o,w,h in shots:
        sc.camera=o
        if draft:w//=2;h//=2
        e.render(o,folder/(o.name+'.png'),w,h)
if __name__=='__main__':
    build('--preview' in sys.argv)

