// Blackthorn Keep. The authoring coordinates are metres. Keep the BTK3
// finish and baked visibility separate from the sRGB dyes on each carving.
struct Grain {
    float n(float2 v) {
        uint2 i=asuint(int2(floor(v)));
        const uint sx=0x9e3779b1u,sy=0x51a54e6du;
        uint4 h=(i.x*sx+i.y*sy)+uint4(0u,sx,sy,sx+sy);
        h=(h^(h>>16))*0x7feb352du;
        h=(h^(h>>15))*0x846ca68bu;
        float4 taps=float4(h)*(1./4294967296.);
        float2 w=frac(v);
        w=w*w*(3.-2.*w);
        return lerp(lerp(taps.x,taps.y,w.x),lerp(taps.z,taps.w,w.x),w.y);
    }
} f;
int id=(int)round(Finish.x);
bool guard=Origin.w==1.25;
float3 p=guard?Sculpt*.01+float3(26.38,20.,.48):Pos*.01-Origin.xyz;
// The cliff actor faces west. Recover the original postern frame for
// the floor bakes, moving marks, bone shelf and the cut-stone seams.
bool cliff=Origin.w==1.125;
if(cliff) p.xy=-p.xy;
float3 N=Parameters.TangentToWorld[2];
float flat=smoothstep(.5,.9,abs(N.z));
float rim=1.-saturate(abs(dot(Eye,N)));
float3 dx=ddx(p),dy=ddy(p);
float2 uv=Coord,ux=ddx(uv),uy=ddy(uv);
float px=max(length(dx),length(dy));
float fine=1.-smoothstep(.001,.009,px);
float mid=1.-smoothstep(.006,.046,px);
bool stairs=Origin.w<-.5;
bool court=Origin.w>1.5;
bool prison=Origin.w>.5 && Origin.w<1.5;
float grade=clamp((p.x-6.)*.5,0.,9.);
float height=p.z-(stairs?(Origin.w<-1.5?-grade:grade):0.);
// The two private stairs use the same handedness. Recover the turn under
// the fragment, including the five level flags at either end (Turnpike.h).
// This is separate from the straight flights at the front of the house.
bool winding=Origin.w==.25;
float2 drum=p.xy-float2(44.6,p.y>0.?15.6:-15.6);
float radius=0.,stepNo=0.;
const float rise=9./55.,turn=6.28318531/30.,startAngle=3.66519143;
[branch] if(winding) {
    radius=length(drum);
    float first=frac((atan2(drum.y,drum.x)-startAngle)/6.28318531)*30.;
    stepNo=first+30.*floor(((p.z+.49)/rise-first)/30.);
    height=p.z-clamp(stepNo,0.,55.)*rise;
}
float wet=prison?1.:(Origin.w<-1.5?smoothstep(.4,5.5,grade):0.);
float2 wall=lerp(float2(p.x+.91*p.y,p.z),p.xy,flat);
float2 wx=ddx(wall),wy=ddy(wall);
float2 q=p.xy+float2(.83,-.53)*p.z;
float age=f.n(q*.57);
float cloud=f.n(q*3.91+.38*age);
float grit=(f.n(q*137.)-.5)*fine;
float fleck=(f.n(q*32.+.43*cloud)-.5)*mid;
float ao=saturate(Finish.y);
float cavity=1.-ao;
float3 tint=guard?max(.001,Paint.rgb):pow(max(Paint.rgb,.005),2.2);
float3 col=tint;
float2 slope=0.;
Occlusion=ao;
Rough=.6;
Metal=0.;
Spec=.28;
Glow=0.;
// Finish changes at joints, so samples use the unbroken UV gradients.
// The offsets disguise resets at instanced bays without dragging the grain.
float2 shift=frac(Paint.rg*float2(29.57,13.19)+Batch*float2(.773,.491));
// The cut below the postern shares the valley sky, mist and sun.
float3 yard=p-float3(27.,12.,0.);
[branch] if(id==79) {
    // Match the dipped strata of the valley even on the cliff actor,
    // which faces back towards the west. Blend projections on the rock
    // normal so the grain wraps around ledges and undersides.
    const float3 dip=float3(.085,-.038,1.);
    float3 world=Pos*.01;
    float3 stepX=cliff?float3(-dx.xy,dx.z):dx;
    float3 stepY=cliff?float3(-dy.xy,dy.z):dy;
    float level=dot(world,dip);
    float3 st=float3(world.xy,-level)*.239;
    float3 sx=float3(stepX.xy,-dot(stepX,dip))*.239;
    float3 sy=float3(stepY.xy,-dot(stepY,dip))*.239;
    float3 w=N*N;
    w*=w;
    w/=max(.001,w.x+w.y+w.z);
    float3 ore=StrataColor.SampleGrad(RockColorSampler,st.yz,sx.yz,sy.yz).rgb*w.x
              +StrataColor.SampleGrad(RockColorSampler,st.xz,sx.xz,sy.xz).rgb*w.y
              +StrataColor.SampleGrad(RockColorSampler,st.xy,sx.xy,sy.xy).rgb*w.z;
    float2 a=StrataNormal.SampleGrad(RockNormalSampler,st.yz,sx.yz,sy.yz).rg*2.-1.;
    float2 b=StrataNormal.SampleGrad(RockNormalSampler,st.xz,sx.xz,sy.xz).rg*2.-1.;
    float2 c=StrataNormal.SampleGrad(RockNormalSampler,st.xy,sx.xy,sy.xy).rg*2.-1.;
    float3 relief=w.x*float3(0.,a.x,-a.y)+w.y*float3(b.x,0.,-b.y)+w.z*float3(c,0.);
    slope=mul(Parameters.TangentToWorld,relief).xy*.79;
    float beds=f.n(float2(dot(world.xy,float2(.34,.23)),level*1.63)+.41*age);
    float run=f.n(world.xy*1.19+.089*world.z+.08*beds);
    float3 lichen=LichenColor.SampleGrad(RockColorSampler,q*.235,
        (dx.xy+float2(.83,-.53)*dx.z)*.235,(dy.xy+float2(.83,-.53)*dy.z)*.235).rgb;
    float moss=smoothstep(.44,.9,.39*N.z+2.91*(lichen.g-lichen.b)+.35*cloud+.19*cavity);
    float damp=smoothstep(.38,.92,run+.19*cavity+.09*beds)*(1.-moss);
    float value=clamp(dot(ore,float3(1.38,4.05,.57)),.23,2.1);
    float3 stone=tint*value*(.54+.83*beds)*(1.-.49*damp);
    col=lerp(stone,lichen*float3(.59,.65,.48),moss*.83);
    Rough=.83-.37*damp;
    Spec=.21+.16*damp;
} else if(id==80) {
    col=tint*(.28+.28*age);
    Rough=.83; Spec=.12;
} else if(id==90) {
    // Overlapping vanes catch the sky along the back and the shoulder.
    float shaft=f.n(uv*float2(157.,28.)+.22*cloud);
    float gloss=pow(rim,2.3)*(.56+.44*flat);
    float3 hue=lerp(float3(.36,.35,.34),float3(.35,.49,.62),gloss);
    col=tint*hue*(.71+.48*shaft+.33*cloud);
    col+=float3(.004,.009,.016)*gloss;
    Spec=.163+.095*shaft;
    Rough=.46+.12*fleck-.115*gloss;
    slope=float2(shaft-.5,grit)*.093;
    Glow=col*(.13+.33*Daylight)*ao;
} else if(id>=83 && id<=89) {
    // The burial shelf sits under the lip of the court. Wet rubble stays
    // dark and the bleached ridges catch light from the mouth of the cleft.
    // The independent height channel follows the actual sloping triangles.
    float2 shelf=(yard.xy-float2(-5.,15.75))*.1;
    float inside=1.-smoothstep(.441,.499,max(abs(shelf.x-.5),abs(shelf.y-.5)));
    float4 field=Burial.SampleGrad(RockNormalSampler,saturate(shelf),dx.xy*.1,dy.xy*.1);
    float gap=yard.z+15.-field.a*5.;
    float bed=(1.-smoothstep(.002,.088,gap+.017*fleck))*inside;
    float2 st=yard.xy+float2(.54,.83)*yard.z;
    float soil=f.n(st*float2(.73,.48)+.46*age);
    float wash=f.n(st*float2(16.7,9.2)+.83*cloud);
    float dirt=saturate(.19+.38*(1.-N.z)+.57*cavity+.37*wash-.16*soil);
    float3 silt=float3(.061,.039,.021)*(.54+.78*cloud);
    float2 stoneAt=uv*.431;
    float3 slag=StrataColor.SampleGrad(RockColorSampler,stoneAt,ux*.431,uy*.431).rgb;
    float2 detail=StrataNormal.SampleGrad(RockNormalSampler,stoneAt,ux*.431,uy*.431).rg*2.-1.;
    float luster=clamp(4.56*slag.g,.39,1.46);
    col=tint*(.73+.38*wash+.22*cloud);
    Spec=.142;
    Rough=.712+.173*wash;
    slope=float2(grit,fleck)*.27;
    if(id==83) {
        float pitting=f.n(st*116.+.18*cloud);
        float ochre=smoothstep(.31,.79,.54*wash+.44*soil+.13*fleck);
        float salt=1.-smoothstep(.01,.047,abs(pitting-.49)+abs(fleck)*.09);
        float stain=smoothstep(.449,.733,.51*wash+.37*cloud+.17*pitting+.22*fleck+.15*bed);
        float pore=smoothstep(.79,.936,pitting+.092*fleck);
        float tarnish=saturate(.43*dirt*dirt+.27*bed+.23*ochre*bed+.075*salt+.39*stain+.19*pore);
        col=lerp(col*float3(.992,.994,.984),silt,tarnish);
        col*=lerp(float3(.98,.961,.934),float3(.74,.62,.49),.37*ochre+.23*bed);
        col*=.94+.21*pitting;
        col*=lerp(float3(1.,1.,1.),float3(.53,.484,.323),stain*.73);
        col*=1.-.17*smoothstep(.67,.92,soil);
        col*=.646-.32*cavity;
        Rough=.47+.34*dirt;
        slope*=.6;
    } else if(id==84) {
        float weave=Twill.SampleGrad(TwillSampler,uv*2.15,ux*2.15,uy*2.15).r;
        col*=.63+.84*weave+.15*grit;
        float fading=f.n(st*float2(34.,16.)+.15*wash);
        col*=.82+.33*fading-.23*bed;
        col*=lerp(float3(1.,1.,1.),float3(.64,.628,.524),smoothstep(.34,.88,fading+.22*wash+.17*bed));
        col=lerp(col,silt,.43*dirt+.16*bed);
        slope+=.13*float2(detail.x,fading-.5);
    } else if(id==85 || id==86) {
        float vein=f.n(uv*float2(.63,3.24)+.32*soil);
        float clear=smoothstep(.34,.79,.55*soil+.52*cloud+.14*wash);
        col*=luster*(.47+.71*vein+.37*clear);
        col=lerp(col,col*float3(.49,.635,.33),clear*flat);
        col*=id==85?.63:.87;
        if(id==85) {
            float contact=dot(field.rgb,float3(.52,.47,.41))*inside;
            float stream=abs(yard.x+.27+.29*sin(1.94*yard.y)+.19*cloud);
            float channel=1.-smoothstep(.04,.74,stream+.125*fleck);
            col*=1.-.25*channel;
            col=lerp(col,col*float3(.71,.57,.38),.39*field.b*inside);
            col*=1.-.79*saturate(contact);
            Occlusion*=1.-.87*saturate(contact);
            clear*=1.-.83*channel;
        }
        Rough=lerp(.388,.832,clear);
        slope=detail*.82+.15*float2(grit,fleck);
        Spec=.059;
    } else if(id==87) {
        float crease=f.n(st*float2(69.,128.)+.58*wash);
        float leathery=smoothstep(.34,.89,.29*soil+.43*wash+.39*crease);
        col=lerp(col*float3(.94,.888,.776)*(.82+.32*leathery),silt,.31*dirt+.23*bed);
        float fissure=smoothstep(.59,.83,.59*crease+.32*wash+.24*fleck);
        col=lerp(col,dot(col,float3(.28,.59,.13))*float3(1.12,1.,.871),.31);
        col*=float3(.748,.842,.867)*(.61+.33*ao-.32*fissure+.106*grit);
        Spec=.128;
        Rough=.614+.21*leathery;
        slope+=float2(.137*(crease-.5),.24*grit);
    } else if(id==88) {
        col*=.52+.37*wash+.3*grit;
        col=lerp(col,silt,.38*dirt);
    }
    Glow=col*lerp(float3(.041,.062,.112),float3(.18,.197,.249),Daylight)*(.35+.65*flat)*ao;
} else if(id==72) {
    // Concentric checks bend through the shallow worn saddle of the block.
    float2 r=yard.xy-float2(.36,6.64);
    float radi=length((r+float2(.052,-.031))*float2(1.,.89))+.009*f.n(r*12.);
    float rings=sin(471.*radi+3.1*f.n(r*9.)+.99*fleck+grit*1.89);
    float cut=f.n(r*float2(152.,5.)+.08*cloud);
    float pool=1.-smoothstep(.12,.32,abs(r.x+.08*r.y)+.123*(cut+cloud-.9));
    float blood=saturate(pool*1.45+smoothstep(.52,.76,.57*cut+.37*cloud+.2*fleck)-.19);
    col=lerp(tint*(.44+.29*cloud+.065*rings*mid+.25*cut),float3(.049,.006,.003)*(.46+.73*cut+.15*grit),blood);
    Rough=.61-.32*blood+.11*cut;
    slope=float2(.063*rings+.12*fleck,.19*grit)*mid;
} else if(id==73 || id==74) {
    float edge=1.-flat;
    float fresh=id==73?1.:.12;
    float grain=f.n(yard.xy*float2(109.,7.3)+.12*cloud)-.5;
    float streak=f.n(yard.xy*float2(320.,23.)+.26*grain)-.5;
    float skin=saturate(.32+.55*grain+.31*fleck-.19*cloud+.28*edge);
    col=tint*(.64+.21*cloud-.26*edge+.13*grain);
    Rough=lerp(.68,.167,fresh)+.132*skin+.052*fleck;
    Spec=lerp(.057,.13,fresh)*(.94-.32*skin);
    Glow=col*float3(.084,.032,.021);
    slope=float2(.018*grain+.011*grit,.008*fleck);
    [branch] if(id==73 && abs(height-.48)<.006) {
        // Measure the wet coat against the actual board tops. Thin patches
        // show the fibres below. Older crust interrupts the sky reflection.
        float2 at=yard.xy-float2(.94,6.43);
        float wash=f.n(at*float2(9.,6.)+.24*cloud+.093*fleck);
        float depth=saturate((height-.48022)*405.+.26*grain+.075*streak);
        float distanceOut=length(at*float2(1.77,1.98));
        float crust=smoothstep(.48,.91,.38*distanceOut+.51*wash+.3*fleck+.13*grit+.16*grain);
        float body=saturate(depth*(1.49-.9*distanceOut-.66*wash+.19*cloud));
        float3 fibres=float3(.071,.0066,.0028)*(.86+.81*grain+.52*streak+.23*fleck);
        col=lerp(fibres,tint*float3(.83,.88,.69),smoothstep(.02,.47,depth));
        col*=.93-.62*body+.24*fleck+.18*grain*(1.-body);
        col=lerp(col,float3(.013,.0011,.0005)*(.76+.38*grit),crust);
        float liquid=smoothstep(.06,.66,depth)*(1.-crust);
        Rough=lerp(.51,.222,liquid)+.04*fleck+.036*grit;
        Spec=lerp(.075,.145,liquid);
        slope+=float2(.116*grain+.066*streak,.092*fleck+.077*grit)*(1.-.83*liquid);
        float sky=.006+.071*pow(rim,4.);
        Glow=lerp(float3(.015,.027,.049),float3(.123,.135,.156),Daylight)
            *sky*liquid*ao*(.31+.69*wash);
    }
} else if(id>=91 && id<=94) {
    // Project in the prop's original drawing space. Keep the two painted
    // faces fixed to the animated hand, even when the figure turns around.
    const float3 down=float3(-.61385024,-.14596439,-.77581073);
    const float3 across=float3(-.78275065,-.01495823,.62215567);
    const float3 face=float3(-.10241732,.98917675,-.10507161);
    float3 local=Sculpt*.01-float3(-.284,-.184,.878);
    float3 v=float3(dot(local,across),dot(local,face),dot(local,down));
    float2 ax=float2(dot(dx,across),dot(dx,down));
    float2 ay=float2(dot(dy,across),dot(dy,down));
    if(id==94) {
        float3 crossGrain=across+.61*face;
        float2 grain=float2(v.z,v.x+.61*v.y);
        float fibre=f.n(grain*float2(6.,483.)+.18*cloud);
        float3 oak=BeamColor.SampleGrad(RockColorSampler,grain,
            float2(ax.y,dot(dx,crossGrain)),float2(ay.y,dot(dy,crossGrain))).rgb;
        float bark=clamp(dot(oak,float3(2.1,3.8,1.4)),.18,1.4);
        float wax=smoothstep(.11,.17,v.z)*(1.-smoothstep(.54,.65,v.z));
        col=tint*(.46+.76*bark+.47*(fibre-.5)*fine+.19*grit);
        float streak=f.n(grain*float2(17.,174.)+.23*cloud);
        float patch=smoothstep(.54,.82,.4*fibre+.44*streak+.16*cloud+.2*grit)*mid;
        col*=.56+.41*wax+.26*streak;
        col=lerp(col,float3(.222,.124,.056),.64*patch);
        Rough=.68-.17*wax+.16*fleck;
        slope=.28*float2(grit,(fibre-.5)*fine);
    } else {
        float2 atlas=float2(.12+v.x+.5*step(0.,v.y),(v.z-.54)/.6);
        float4 wear=CourtPatina.SampleGrad(RockNormalSampler,atlas,ax*float2(1.,1./.6),ay*float2(1.,1./.6));
        float2 hammer=PatinaNormal.SampleGrad(RockNormalSampler,uv*2.8,ux*2.8,uy*2.8).rg*2.-1.;
        float pit=(1.-smoothstep(.075,.43,wear.a))*mid;
        float scratch=wear.b*mid;
        float oxide=saturate(wear.r+.48*cavity+.28*pit);
        float3 rust=lerp(float3(.043,.013,.006),float3(.185,.062,.017),saturate(.39+fleck+.5*wear.a));
        float3 bare=tint*(.68+.57*wear.a+.17*grit);
        col=lerp(bare,rust,oxide*(id==93?.53:.87));
        col=lerp(col,float3(.45,.39,.31),scratch*.81);
        col*=1.-.85*pit;
        // Dried residue breaks into dull brown crust and thinner red streaks.
        float stain=wear.g;
        float3 crust=lerp(float3(.14,.014,.004),float3(.057,.003,.0012),smoothstep(.4,1.,stain));
        col=lerp(col,crust*(.82+.48*wear.a+.4*grit+.42*fleck),stain);
        Metal=lerp(.81,.19,oxide)*(1.-stain);
        Rough=lerp((id==92?.32:.43)+.31*oxide-.12*scratch,.74+.095*fleck,stain);
        Spec=lerp(.41,.17,stain);
        slope=hammer*(.4+.23*oxide)+float2(grit,wear.a-.5)*.24*mid;
    }
} else if(id==75) {
    float3 v=Sculpt*.01;
    float freckle=smoothstep(.79,.95,.56*f.n(v.xz*221.)+.44*f.n(v.zy*183.));
    float marble=.57*f.n(v.xz*19.+.26*cloud)+.43*f.n(v.yz*26.);
    float pores=.54*f.n(v.xz*397.)+.46*f.n(v.yz*473.);
    col*=float3(.696,.732,.735)*(.69+.34*marble+.25*pores-.16*freckle*mid);
    col*=lerp(float3(.86,.766,.731),float3(1.,.982,.924),smoothstep(.28,.85,cloud+.17*fleck));
    col+=tint*float3(.115,.082,.067)*pow(rim,3.);
    Rough=.547+.13*marble+.18*grit;
    Spec=.176;
    slope=float2(grit,pores-.5)*.194;
} else if(id==76) {
    float2 tow=uv*float2(353.,295.)+.289*f.n(q*51.);
    float2 thread=sin(tow*6.283);
    float weave=.094*thread.x*thread.y+.205*grit;
    float cloth=Twill.SampleGrad(TwillSampler,uv*3.04,ux*3.04,uy*3.04).r;
    col*=.387+.63*cloth+.19*fleck+.15*age+weave*fine;
    float fray=f.n(uv*float2(132.,8.))-.5;
    col*=float3(.865,.895,.871)*(.988+.22*fray+.174*grit);
    // Stiff, discoloured cloth around the two apertures.
    float slit=length((abs(Sculpt.xz*.01)-float2(.033,1.78))*float2(27.,41.));
    col*=.52+.48*smoothstep(.42,1.73,slit);
    col+=sqrt(tint)*pow(rim,3.)*.063;
    slope=thread*.22*fine+.14*float2(grit,fleck);
    Rough=.893; Spec=.137;
} else if(id==77) {
    float white=step(.46,tint.r);
    float lid=1.-smoothstep(.08,.92,abs(Sculpt.z-177.98));
    float cornea=saturate(1.-abs(Sculpt.z-177.98)*.83);
    col=tint*lerp(.66,.252+.16*lid,white)*float3(1.,.923,.891);
    Rough=.29-.083*cornea; Spec=.192;
    Glow=tint*(.014+.025*cornea);
} else if(id==78) {
    float2 bib=yard.xz-float2(-.62,1.56);
    float runs=f.n(bib*float2(51.,5.)+.081*age);
    float stain=smoothstep(.53,.76,.21*cloud+.4*runs+.217*age+.22*fleck+.07*grit+.22*exp(-7.*abs(bib.x)));
    float scuff=f.n(bib*float2(136.,97.)+.27*cloud);
    float2 worn=BeamNormal.SampleGrad(RockNormalSampler,uv*1.6,ux*1.6,uy*1.6).rg*2.-1.;
    col=lerp(tint*(.59+.284*cloud+.24*grit+.4*scuff),float3(.039,.003,.001)*(.23+.62*runs+.32*scuff),stain);
    Rough=.483+.196*age-.164*stain+.17*fleck;
    slope=worn*.427+.197*float2(grit,scuff-.5);
} else if(id==57 || id==23 || id==42) {
    // Flashed glass and striations. Dim the old border, preserve the cool
    // light of the diamond quarries and the heraldic reds and ambers.
    float wisp=f.n(uv*float2(14.,2.4)+.32*cloud);
    float ripple=f.n(uv*float2(37.,23.)+.67*cloud);
    float pit=smoothstep(.78,.96,f.n(uv*88.))*mid;
    float clear=(.45+.4*wisp+.45*cloud+.43*fleck-.32*pit)*(.63+.62*ripple);
    float3 blue=lerp(float3(.34,.56,.95),float3(1.04,.97,.91),Daylight);
    float3 enamel=lerp(tint,dot(tint,float3(.24,.65,.11)).xxx,.065);
    Glow=(.004+enamel)*(stairs?float3(1.,.88,.7):blue)*clear*(stairs?1.22:.3+Daylight*1.05)*ao;
    Spec=.14;
    Rough=.31+.1*wisp;
    slope=.126*(float2(wisp,ripple)-.5);
    col*=.096;
} else if(id==61) {
    float heat=f.n(q*17.+float2(.12*TimeSec,0.));
    float clinker=smoothstep(.18,.89,.39*heat+.23*cloud+.5*f.n(q*62.));
    Glow=tint*float3(3.92,1.64,.28)*(.22+1.06*clinker)*(.87+.13*sin(TimeSec*2.6+15.*age));
    Rough=.89;
    col*=.116;
} else if(id==51) {
    float pulse=.94+.06*sin(5.13*TimeSec+dot(p.xy,float2(2.,-1.5)));
    Glow=float3(10.,3.34,.74)*pulse;
} else if(id==53) {
    // Beeswax with fine vertical flow lines and warm translucency at the rim.
    float wax=f.n(wall*float2(193.,13.)+.23*cloud);
    col*=.68+.29*cloud+.15*wax;
    Glow=tint*float3(.24,.064,.012)*ao*(.44+rim);
    Rough=.5+.13*wax;
    slope.x=.085*(wax-.5)*mid;
} else if(id==33) {
    // Charts align the U axis to each individual timber.
    [branch] if(winding && radius<.88) {
        // Unroll the bent oak along its centreline. The grain follows the
        // rise of the handrail without jumping axes at each quarter turn.
        float2 radial=drum/max(.01,radius);
        float3 crossRail=float3(radial+.46*float2(-radial.y,radial.x),-.46*.72*turn/rise);
        uv=float2(1.36*p.z,radius+.46*.72*turn*(stepNo-(p.z-.98)/rise));
        ux=float2(1.36*dx.z,dot(crossRail,dx));
        uy=float2(1.36*dy.z,dot(crossRail,dy));
    }
    float2 rate=float2(.68,.87);
    float2 st=uv*rate+shift;
    float3 wood=BeamColor.SampleGrad(RockColorSampler,st,ux*rate,uy*rate).rgb;
    float2 arm=BeamARM.SampleGrad(RockNormalSampler,st,ux*rate,uy*rate).rg;
    float2 grain=BeamNormal.SampleGrad(RockNormalSampler,st,ux*rate,uy*rate).rg*2.-1.;
    float grainLine=(f.n(uv*float2(5.2,283.)+.14*cloud)-.5)*fine;
    float wax=smoothstep(.25,.77,age+.23*fleck)*ao;
    float stain=smoothstep(.44,.93,.55*cloud+.46*age+.27*cavity+.24*fleck);
    col*=clamp(.124+float3(12.9,16.6,20.4)*wood,.19,2.7)*(.92+.51*grainLine+.29*grit);
    col=lerp(col,float3(.045,.028,.016),.57*stain);
    col+=float3(.024,.015,.008)*smoothstep(.58,.86,cloud+.28*grainLine)*ao;
    Occlusion*=.21+.79*arm.x;
    Rough=clamp(.274+.54*arm.y-.123*wax+.075*grainLine+.11*stain,.32,.84);
    slope=grain*.91+float2(grit*.06,grainLine*.166);
    if(!cliff && !guard) {
        // The varnish fails in narrow streaks with the grain. Worn
        // table lips expose warm oak beneath the old stain.
        float split=f.n(uv*float2(2.71,81.8)+.17*age);
        float cuts=f.n(uv*float2(15.,209.)+.12*split);
        float check=smoothstep(.71,.89,split+.11*fleck)*smoothstep(.44,.72,cuts)*mid;
        float handling=(1.-smoothstep(.48,1.34,abs(height-.93)))*saturate(.7*ao+.3*flat);
        float polish=smoothstep(.49,.76,.47*cloud+.35*age+.38*split+.23*grit)*handling;
        float foot=(1.-smoothstep(.02,.34+.18*age,height))*(.43+.53*cloud+.22*fleck);
        col*=1.-.48*check;
        col=lerp(col,col*float3(.57,.48,.43),saturate(foot));
        col=lerp(col,col*float3(1.19,1.09,.98)+float3(.042,.019,.008),polish*.8);
        slope+=float2(.01,.21)*check;
        Rough=lerp(Rough+.075*foot,.376+.09*grainLine,.67*polish);
        if(winding && radius<.88) {
            float rubbed=saturate(.53+.54*N.z+.19*split+.21*fleck)*ao;
            col*=lerp(float3(.46,.398,.327),float3(.966,.856,.768),rubbed);
            slope*=1.-.62*rubbed;
            Rough=lerp(.63,.292+.09*grainLine,rubbed);
        }
    }
} else if(id==25 || id==34 || id==38 || id==35 || id==59) {
    bool gilt=id==59;
    float2 st=uv*1.26+shift;
    float3 plate=PatinaColor.SampleGrad(RockColorSampler,st,ux*1.26,uy*1.26).rgb;
    float3 arm=PatinaARM.SampleGrad(RockNormalSampler,st,ux*1.26,uy*1.26).rgb;
    float2 hammer=PatinaNormal.SampleGrad(RockNormalSampler,st,ux*1.26,uy*1.26).rg*2.-1.;
    float score=(f.n(uv*float2(18.,474.)+.68*age)-.5)*fine;
    float distress=.46*cloud+.24*age+.23*arm.g+.39*fleck+.23*grit+.69*cavity;
    float oxide=smoothstep(.52,.85,distress+.155*wet);
    float wash=saturate(dot(plate,float3(.92,1.97,.53)));
    float3 scale=gilt?float3(.032,.07,.052):float3(.105,.041,.016);
    col=tint*(.7+.46*wash+.16*cloud+.27*grit+.2*score);
    col=lerp(col,scale*(.25+wash+.17*fleck),oxide*(gilt?.76:.89));
    if(cliff && yard.y>4. && yard.y<9. && abs(yard.x)<2.49 && !gilt) {
        col=lerp(tint*float3(.71,.78,.816),col,.236);
        oxide*=.41;
    }
    col+=.017*(1.-oxide)*smoothstep(.26,.52,score+.13*grit);
    Metal=lerp(gilt?.86:.78,.13,oxide);
    Rough=clamp((gilt?.246:.368)+.23*arm.g+.27*oxide+.12*score+.13*grit,.23,.91);
    Spec=.39;
    Occlusion*=.27+.73*arm.r;
    slope=hammer*(.39+.61*oxide)+float2(score,grit)*.13;
    // Thumbs polish the top of the balustrade and the undersides
    // of handles. Corrosion collects at the collar and bolt shank.
    if(!cliff && !guard) {
        float grasp=1.-smoothstep(.072,.24,abs(height-1.07));
        float handled=(stairs || winding?grasp:grasp*.43)*smoothstep(.19,.92,ao)*(.59+.41*cloud);
        float bloom=smoothstep(.54,.85,.56*age+.31*arm.g+.26*fleck+.28*cavity+.21*wet);
        float3 ox=gilt?float3(.047,.092,.072):float3(.123,.049,.019);
        col=lerp(col,ox*(.65+.7*wash),bloom*(gilt?.54:.78)*(1.-handled));
        col+=float3(.085,.066,.043)*handled;
        Rough=lerp(Rough+.115*bloom,.273+.045*grit,handled);
        Metal=lerp(Metal,.85,handled);
        if(gilt) {
            // Gold leaf is laid over red bole. At the edges the rubbed
            // leaf breaks into spots, exposing the dull ground beneath.
            float curl=saturate(2.1*length(hammer)+.74*abs(score)+.41*abs(grit));
            float loss=smoothstep(.62,.88,.46*cloud+.31*curl+.19*age+.34*fleck+.39*cavity);
            float old=saturate(.53*oxide+.31*cavity+.38*loss);
            col*=lerp(float3(.897,.961,.895),float3(.426,.367,.29),old);
            col=lerp(col,float3(.092,.029,.012)*(.47+.66*wash),loss*.79);
            Metal=lerp(Metal,.086,loss);
            Rough=lerp(Rough,.714,loss)+.046*curl;
            slope+=hammer*(.23+.26*old);
        }
    }
} else if(id==56 || id==36 || id==44 || id==66 || id==67) {
    // Tightly woven damask, a sheared velvet field and individual gilt stitches.
    // Rough Linen covers about 30 cm of real cloth. Preserve the dye
    // from the tailor's mesh and use the scan for yarn and surface relief.
    float rate=id==67?4.5:id==66?5.:3.333;
    float2 st=uv*rate;
    float yarn=LinenColor.SampleGrad(RockColorSampler,st,ux*rate,uy*rate).g;
    float2 fibreSlope=LinenNormal.SampleGrad(RockNormalSampler,st,ux*rate,uy*rate).rg*2.-1.;
    float cloth=saturate(.33+1.08*(yarn-.402));
    float2 d=uv*float2(66.,74.);
    float warp=sin(d.x*6.283)*sin(d.y*6.283)*fine;
    float2 a=uv*float2(11.43,16.1);
    float knot=abs(sin(a.x+.68*sin(a.y)))*abs(sin(a.y-.49*sin(a.x)));
    float pile=(smoothstep(.42,.51,knot)-smoothstep(.58,.68,knot))*(.47+.53*mid);
    float faded=smoothstep(.57,.84,.52*age+.43*cloud+.26*fleck+.26*cavity);
    col*=.67+.84*cloth+.23*grit+.21*fleck+.155*pile+.086*warp;
    col=lerp(col,float3(.097,.056,.028),.295*faded);
    col+=sqrt(tint)*pow(rim,3.)*(id==67?.094:.043)*(.32+cloth);
    Spec=id==67?.27:.16;
    Rough=id==67?.708:.846;
    if(id==66) {
        Metal=.39;
        Rough=.46+.12*cloth+.059*warp;
        col*=.98+.12*warp;
    }
    slope=fibreSlope*(id==66?.61:.88)+float2(.23*warp,grit-.19*warp)*.12;
    if(id==67) {
        // Cut velvet changes shade where the pile has been brushed
        // across the ground weave. The sheen follows the tangent of
        // each fold, with the most visible change at a grazing angle.
        float nap=2.*f.n(uv*float2(14.,4.7)+.38*cloud)-1.;
        float lay=dot(Eye,Parameters.TangentToWorld[1]);
        float sheen=pow(rim,2.1)*saturate(.52+.46*nap*lay+.22*cloth);
        col*=.706+.112*nap+.074*warp+.102*pile;
        col+=sqrt(tint)*float3(.169,.158,.14)*sheen*ao;
        Rough=.765+.076*nap-.19*sheen;
        slope*=.716;
    }
    if(!guard && !cliff) {
        float rug=(1.-smoothstep(.046,.128,abs(height)))*flat;
        float wear=(1.-smoothstep(.26,1.54,abs(p.y)+.37*fleck))*rug;
        float fibre=smoothstep(.44,.78,.55*cloud+.29*age+.28*cloth+.29*fleck+.12*grit);
        float loss=saturate((.13+.55*wear+.23*rug)*fibre+.21*cavity);
        float luma=dot(col,float3(.37,.5,.13));
        col=lerp(col,luma*float3(1.22,1.01,.79)+float3(.014,.011,.008),loss*.76);
        col*=1.-.19*rug*(1.-wear);
        Rough=lerp(Rough,.83,loss);
        slope*=1.-.39*wear;
    }
} else if(id==62 || id==63 || id==64 || id==65 || id==68 || id==69 || id==70 || id==71) {
    // The small objects need their own response to the same candlelight.
    float2 st=uv*2.15+shift;
    float2 micro=FloorNormal.SampleGrad(RockNormalSampler,st,ux*2.15,uy*2.15).rg*2.-1.;
    float speck=f.n(q*81.+cloud);
    if(id==62) {
        // Thrown stoneware. Fine wheel striations and iron pinholes in the glaze.
        float slip=sin(p.z*942.+.58*speck+.86*cloud)*fine*(1.-flat);
        float pits=smoothstep(.79,.96,speck+.22*grit)*mid;
        col*=.78+.34*cloud+.045*slip-.59*pits+.17*fleck;
        col+=float3(.034,.022,.01)*rim;
        Rough=.25+.16*speck+.43*pits;
        slope=micro*.19+float2(.08*grit,.023*slip);
        Spec=.42;
    } else if(id==63 || id==70) {
        float fibre=(f.n(uv*float2(17.,325.))-.5)*fine;
        col*=.87+.25*cloud+.15*fleck+.34*fibre+.14*grit;
        col*=lerp(1.,float3(.77,.61,.44),smoothstep(.57,1.,speck+.25*age));
        Rough=.83;
        Spec=.14;
        slope=micro*.24+float2(grit,fibre)*.15;
    } else if(id==64) {
        float pore=smoothstep(.4,.87,speck+.44*grit);
        col*=.71+.44*cloud+.21*pore+.12*grit;
        col+=float3(.018,.007,.004)*smoothstep(.8,1.,age+.25*speck);
        Rough=.38+.23*pore+.1*fleck;
        slope=micro*.59+float2(grit,fleck)*.24;
    } else if(id==71) {
        // Scored rye. The high crust catches flour, the heel stays dark.
        float porous=f.n(q*186.)*.57+.43*speck;
        float blister=smoothstep(.61,.91,porous+.31*grit)*mid;
        float flour=smoothstep(.61,.84,cloud*.36+speck*.58+.31*fleck)*flat;
        col*=.74+.34*porous-.49*blister+.31*grit;
        col=lerp(col,float3(.73,.58,.41),flour*.46);
        Rough=.74+.16*blister;
        Spec=.14;
        slope=micro*.77+float2(grit,fleck)*.32;
    } else if(id==65) {
        float3 skin=Peel.SampleGrad(RockNormalSampler,uv*1.87+shift,ux*1.87,uy*1.87).rgb;
        float crust=smoothstep(.64,.9,Paint.r)*smoothstep(.32,.54,Paint.g);
        col*=.55+.6*skin.r+.34*speck+.41*grit+.22*fleck;
        col+=float3(.137,.064,.016)*smoothstep(.75,.95,skin.b+.285*grit);
        Rough=lerp(.41,.72,crust)+.12*speck;
        slope=micro*(.17+.52*crust)+float2(grit,fleck)*.12;
    } else if(id==68) {
        // A dark body beneath the cut faces. Keep small, sharp reflections
        // from the actual light sources, with a lighter transmitted edge.
        float inclusion=smoothstep(.64,.9,.48*cloud+.52*speck+.28*fleck);
        Rough=.132+.056*inclusion;
        Spec=.62;
        Metal=.06;
        col*=.18+.19*cloud+.23*rim-.081*inclusion;
        Glow=col*(.034+.43*rim*rim)*ao;
    } else {
        // Sheltered damp cistern. No animated normal or specular breakup.
        Rough=.218;
        Spec=.37;
        slope=micro*.076;
        // On the flags the water is only a few millimetres deep. Keep
        // the underlying aggregate visible through it.
        if(height<.035 && p.x<45.3) {
            float silt=RockColor.SampleGrad(RockColorSampler,p.xy*.78,dx.xy*.78,dy.xy*.78).g;
            col=lerp(float3(.056,.058,.047),float3(.133,.13,.11),saturate(12.*silt))*(.61+.61*cloud);
            Rough+=.133*speck;
            slope+=micro*.16;
        }
    }
} else {
    bool marble=id==58;
    bool flag=id==55 || id==43;
    // Combining a fine, even aggregate with a much broader mineral bed
    // preserves chisel marks at arm's length without painting boulders on walls.
    float scale=flag?.72:.97;
    float2 st=uv*scale+shift;
    float2 a=ux*scale,b=uy*scale;
    float3 stone=RockColor.SampleGrad(RockColorSampler,st,a,b).rgb;
    float2 chips=RockNormal.SampleGrad(RockNormalSampler,st,a,b).rg*2.-1.;
    float3 ore=StrataColor.SampleGrad(RockColorSampler,st*.89,a*.89,b*.89).rgb;
    float2 bed=StrataNormal.SampleGrad(RockNormalSampler,st*.89,a*.89,b*.89).rg*2.-1.;
    float2 pores=uv*1.47+shift.yx;
    float aggregate=FloorColor.SampleGrad(RockColorSampler,pores,ux*1.47,uy*1.47).g;
    float2 relief=FloorNormal.SampleGrad(RockNormalSampler,pores,ux*1.47,uy*1.47).rg*2.-1.;
    float2 arm=FloorARM.SampleGrad(RockNormalSampler,pores,ux*1.47,uy*1.47).rg;
    float grain=clamp(dot(stone,float3(8.7,17.1,3.2)),.16,1.82);
    float body=clamp(dot(ore,float3(1.38,4.05,.57)),.21,1.98);
    float tooth=clamp(.17+aggregate*13.6,.24,1.54);
    float verge=winding?abs(radius-1.62):stairs?abs(abs(p.y)-15.):abs(p.y);
    float walkers=1.-smoothstep(stairs?.69:1.4,stairs?2.7:4.1,verge+.31*cloud);
    float polish=(flag && !winding?walkers:0.)*smoothstep(.11,.77,.61*age+.41*cloud)*ao;
    float base=1.-smoothstep(.04,1.18+.61*age,height);
    float soot=smoothstep(.44,.94,.5*age+.44*cloud+.34*fleck+.43*cavity+.11*base);
    float scars=smoothstep(.47,.86,.42*abs(bed.x)+.42*abs(chips.y)+.29*cloud+.35*cavity+.3*fleck);
    float mineral=.32*grain+.31*body+.37*tooth;
    col*=clamp(mineral,.31,1.42)*(.89+.28*cloud+.26*grit+.14*fleck);
    col*=lerp(1.,float3(.554,.47,.41),soot);
    col*=1.-.47*scars;
    slope=(chips*.61+bed*.55+relief*.68)*(1.-.51*polish)+float2(grit,fleck)*.135;
    Rough=flag?.411+.24*arm.g-.108*polish+.1*fleck:.55+.21*arm.g+.15*cloud;
    Occlusion*=.21+.79*arm.r;
    if(marble) {
        // A cut vein, branching iron bleed and tiny carbonate inclusions
        // beneath a much smoother surface than the limestone of the vault.
        float2 band=uv*float2(1.28,2.36)+shift;
        float fold=f.n(band+.33*cloud+.17*bed);
        float seamDist=abs(fold+.148*(body-.72)+.067*fleck-.461);
        float vein=1.-smoothstep(.004,.032,seamDist);
        float halo=1.-smoothstep(.009,.139,seamDist);
        float calcite=smoothstep(.68,.91,fold+.16*fleck+.14*grain);
        col=tint*(.44+.23*fold+.16*age+.13*grain+.13*tooth+.11*grit-.29*vein-.14*halo);
        col+=float3(.042,.039,.035)*calcite;
        slope=chips*.192+bed*.11+relief*.23;
        Rough=.316+.134*arm.g+.073*fleck+.095*soot;
    }
    // Water follows the face of the wall, collecting in shadowed joints.
    float tide=f.n(wall*float2(1.67,.64)+.21*cloud);
    float drip=lerp(f.n(wall*float2(13.76,.64)+.08*age),cloud,flat);
    float leak=lerp(f.n(wall*float2(48.02,2.69)+.065*cloud),age,flat);
    float vertical=1.-flat;
    float bedDirt=.23*base+.32*cavity+.14*vertical+.27*cloud+.22*drip+.18*fleck+.13*leak;
    float dirt=smoothstep(.53,.96,bedDirt);
    col*=lerp(1.,float3(.46,.39,.31),dirt);
    Rough+=.13*dirt;
    [branch] if(!cliff && !guard) {
        // Boot polish follows the circuit around the gallery and the
        // crossing between the trestles, then the runner below.
        float side=abs(p.y);
        float route=stairs?abs(side-15.):abs(p.y);
        if(winding) {
            route=abs(radius-(1.62+.13*sin(.32*stepNo)));
            if(radius>1.8 && drum.x<0. && abs(height)<.1 && (p.z<.05 || p.z>8.95))
                route=min(route,abs(drum.y));
        } else if(!stairs && side>12.) {
            float cross=abs(p.x-(prison?(p.y>0.?27.:33.):39.));
            if(court && side>24.5) cross=min(cross,min(min(abs(p.x-7.5),abs(p.x-16.5)),min(abs(p.x-27.5),abs(p.x-36.))));
            if(prison && p.y<0.) cross=min(cross,abs(p.x-21.));
            route=min(abs(side-(court?23.:prison?28.4:24.3)),cross);
        } else if(!stairs) {
            route=min(route,min(abs(side-9.63),abs(p.x-(prison?27.:39.))));
            if(court) route=min(abs(side-9.63),min(abs(p.x-6.),abs(p.x-46.45)));
            if(!prison && !court) route=min(route,min(abs(side-2.11),abs(p.x-33.)));
        }
        float wander=winding?.19*(cloud-.5)+.064*fleck:.46*(cloud-.5)+.19*fleck;
        float pressure=(1.-smoothstep(.21,winding?.714:1.52,route+wander))*(winding?saturate(N.z):flat);
        float floorBand=1.-smoothstep(.08,.21,abs(height));
        float contact=pressure*floorBand*saturate(.38+.55*age+.48*cloud+.28*fleck);
        float lip=stairs?(1.-smoothstep(.035,.29,abs(frac(3.*p.x+.5)-.5))):0.;
        bool tread=winding && stepNo>0. && stepNo<55. && flag;
        if(tread) lip=1.-smoothstep(.054,.5,frac(stepNo));
        float grind=contact*(.41+.49*lip+.24*age);
        Rough=lerp(Rough,prison?.356:.304,grind);
        slope*=1.-.32*grind;
        col*=1.+.29*grind;
        // Each ashlar samples a different portion of a branching stone
        // fracture. A narrow chalky lip follows a darker, recessed core.
        float2 cr=wall*.112+shift;
        float fissure=Residence.SampleGrad(RockNormalSampler,cr,wx*.112,wy*.112).a;
        float damage=fissure*saturate(.52+1.3*age+.43*fleck-.64*contact)*mid;
        float chalk=smoothstep(.035,.22,damage)*(1.-smoothstep(.19,.41,damage));
        float split=smoothstep(.16,.72,damage);
        col=col*(1.-.67*split)+float3(.035,.029,.021)*chalk*ao;
        slope+=float2(.19,-.24)*(split-.37*chalk);
        Rough+=.14*split;
        // High water marks follow the bottom courses. Only a small
        // amount of damp reaches the maintained upper lodgings.
        float tideLine=(prison?.86:court?.15:.42)*(.37+.49*tide+.49*age+.52*drip+.12*fleck);
        float splash=(1.-smoothstep(tideLine-.11,tideLine+.21,height))*(1.-flat);
        float edge=(1.-smoothstep(.008,.053,abs(tideLine-height)))*splash;
        float salt=smoothstep(.48,.87,.42*cloud+.38*tide+.31*leak+.28*grit);
        float rust=vertical*smoothstep(.65,.94,drip+.17*cloud+.18*fleck)*smoothstep(.3,.76,tide);
        float grime=saturate((.44*splash+.23*rust+.16*floorBand*flat*(1.-pressure))*(.49+.74*cloud+.51*fleck));
        // The sheltered drum is dry. Leave its kick marks separate from
        // the moisture band at floor level in the halls and undercroft.
        if(winding) grime*=.27;
        col*=lerp(1.,float3(.29,.244,.162),grime);
        col+=float3(.073,.066,.046)*edge*salt;
        Rough+=.083*grime-.16*rust*wet;
        [branch] if(winding) {
            // Dry grit in the corners, ochre dust in the toe of the joint
            // and a much finer stone finish under the turning foot.
            float facing=saturate(N.z);
            float toe=tread?smoothstep(.73,.987,frac(stepNo)+.057*fleck):0.;
            float scuff=saturate((1.-pressure)*.48+.3*toe+.67*cavity+.21*fleck+.11*grit);
            float dirtLine=(1.-smoothstep(.04,.351,height+.09*fleck+.04*leak))*scuff;
            col*=lerp(float3(.818,.841,.87),float3(.509,.461,.392),dirtLine);
            col*=1.-.144*toe*facing;
            // Broad, soft wear across the stone, with a brighter line
            // along the nose. Leave the sides coarse and the risers dry.
            float rub=pressure*floorBand*saturate(.58+.34*age+.17*lip+.16*fleck);
            Rough=lerp(Rough+.09*dirtLine,.322+.061*fleck,rub);
            slope*=1.-.46*rub;

            // Deposits spread above each of the five lantern backplates.
            float lamp=stepNo<11.?5.:stepNo<22.5?17.:stepNo<34.?28.:stepNo<45.5?40.:51.;
            float above=p.z-(lamp*rise+2.05);
            float across=abs(.536*(stepNo-lamp)+.074*(drip-.5)+.029*fleck);
            float plume=(1.-smoothstep(.025,.155+.22*saturate(above),across))
                       *smoothstep(.08,.48,above)*(1.-smoothstep(.49,1.93,above));
            float plate=1.-smoothstep(.12,.24,max(across,abs(above+.04)-.514));
            float smoke=saturate((.65*plate+plume)*(.41+.49*tide+.31*cloud+.32*fleck))
                        *smoothstep(2.41,2.515,radius);
            col*=1.-.773*smoke;
            Rough+=.1*smoke;
        }
        // Soot rises from the kitchen cauldrons and
        // bake ovens, thinning and widening above the lintel.
        if(!prison && !court && !stairs && !winding) {
            float flue=min(
                max(abs(p.x-22.9)-2.36,p.y+33.25),
                max(abs(p.x-9.1)-1.48,p.y+33.38));
            float smoke=(1.-smoothstep(-.51,1.18+.17*height,flue+.64*cloud+.34*fleck))
                       *(1.-smoothstep(3.7,7.9,height))*(.44+.61*tide+.15*drip);
            col*=1.-.59*saturate(smoke);
            Rough+=.14*smoke;
        }
    }
    [branch] if(wet>0.) {
        float2 axis=wall*.383+float2(.117,.25);
        float3 moss=LichenColor.SampleGrad(RockColorSampler,axis,wx*.383,wy*.383).rgb;
        float2 crust=LichenNormal.SampleGrad(RockNormalSampler,axis,wx*.383,wy*.383).rg*2.-1.;
        float stain=.23*tide+.16*age+.22*cloud+.18*drip+.18*leak+.25*fleck+.18*grit;
        float edge=smoothstep(stairs?1.1:2.61,stairs?2.9:6.,verge);
        float damp=saturate(.27*base+.29*vertical+.39*cavity+.38*stain);
        float deposit=stain+.31*damp+.17*base+.15*cavity;
        float porous=lerp(.16+.65*edge,1.,vertical)*wet;
        float mould=smoothstep(.633,.921,deposit)*porous;
        float black=smoothstep(.79,1.,deposit);
        float salt=(1.-smoothstep(.002,.046,abs(deposit-.68)))*porous*leak;
        float3 colonies=clamp(moss*float3(.4,.76,.25),.006,.157);
        colonies=lerp(colonies,float3(.048,.067,.022)*(.21+1.32*leak),.35);
        col=lerp(col,colonies*(1.-.6*black),mould*.85);
        col+=float3(.063,.062,.049)*salt;
        slope+=crust*(.47*mould+.26*salt);
        float film=smoothstep(.33,.86,drip+.25*age)*damp*wet;
        Rough=lerp(Rough,.269,film*(1.-.52*mould));
        col*=1.-.26*film;
    }
}

if((cliff || guard) && yard.y>.015 && id<72) {
    // Rain-darkened planking and windward stone. The centre dries first.
    float darken=smoothstep(.22,.75,.43*age+.59*cloud+.14*fleck);
    if(id==33) {
        col*=float3(.48,.471,.463)*(.8+.26*cloud);
        Rough=.39+.31*darken+.096*fleck;
        Spec=.187;
        [branch] if(abs(height-.48)<.015 && yard.x>.24 && yard.x<1.98 && yard.y>5.14 && yard.y<7.55) {
            // Oxidised film wicks into the board fibres beyond the wet lobes.
            float2 plank=yard.xy;
            float wick=f.n(plank*float2(129.,6.4)+.17*cloud)-.5;
            float furrow=f.n(plank*float2(365.,17.2)+.12*age)-.5;
            float seam=abs(frac(plank.x*(22./4.92)+.5)-.5);
            float lip=1.-smoothstep(.012,.104,seam);
            float2 w=plank+float2(.041*fleck,.064*wick+.034*fleck+.019*furrow);
            float d=length((w-float2(1.018,6.45))/float2(.478,.365));
            d=min(d,length((w-float2(.819,6.145))/float2(.202,.254)));
            d=min(d,length((w-float2(.913,6.65))/float2(.16,.234)));
            d=min(d,length((w-float2(1.36,6.37))/float2(.192,.171)));
            d=min(d,length((w-float2(1.174,6.187))/float2(.151,.136)));
            float film=d-.121*fleck-.061*grit-.23*wick;
            float soak=1.-smoothstep(1.01,1.36,film);
            float capillary=lip*(1.-smoothstep(.48,.91,abs(w.y-6.31)+.67*abs(w.x-1.02)+.15*wick));
            float oxidised=1.-smoothstep(.52,.89,length((w-float2(.94,6.39))*float2(.94,.97))+.11*fleck+.12*wick);
            col*=lerp(1.,float3(.79,.51,.48),oxidised*(.81+.27*furrow));
            float coverage=saturate(max(soak,capillary));
            float3 stainWood=col*float3(.64,.138,.084)+float3(.023,.0018,.001)*(.69+.28*cloud+.15*wick);
            col=lerp(col,stainWood,coverage);
            Rough=lerp(Rough,.35+.08*wick,coverage);
            Spec=lerp(Spec,.135,coverage);
        }
    }
    if(id==54 || id==55) {
        col*=.46+.14*darken;
        Spec*=.63;
        Rough=.366+.321*darken;
    }
}

// Match the baked masks to the receiver, never to the object on top.
// Compute derivatives before branching so the mask stays stable in motion.
float shade=0.;
[branch] if(cliff && yard.y>.005 && flat>.3) {
    bool deck=abs(height-.48)<.036 && abs(yard.x)<2.52 && yard.y>4.8 && yard.y<9.3;
    float2 stepUV=deck?float2(.25/5.12,.5/5.76):float2(.25/12.8,.5/12.8);
    float2 at=deck?(yard.xy-float2(-2.56,4.))*stepUV+float2(.75,.5)
                  :(yard.xy-float2(-6.4,-.2))*stepUV+float2(.75,0.);
    if(deck || (abs(height)<.075 && abs(yard.x)<6.25 && yard.y<12.48))
        shade=Contact.SampleGrad(RockNormalSampler,at,dx.xy*stepUV,dy.xy*stepUV).a*flat;
} else if(!stairs && height<.12 && abs(p.y)<12.) {
    float2 plan=clamp(p.xy/float2(48,24)+float2(0,.5),.002,.998);
    float3 shadow=Contact.SampleGrad(RockNormalSampler,plan,dx.xy/float2(48,24),dy.xy/float2(48,24)).rgb;
    shade=(court?shadow.g:(prison?shadow.b:shadow.r))*(1.-smoothstep(.043,.12,height))*(.39+.61*flat);
} else if(!stairs && flat>.35) {
    float2 at=float2(.9,.2), k=0.;
    float2 gradX=dx.xy, gradY=dy.xy;
    float receive=0.;
    [branch] if(court && abs(height-.845)<.022 && abs(abs(p.x-6.)-3.)<.736) {
        float s=p.y>0.?1.:-1.;
        bool other=(p.x<6.)==(s>0.);
        float2 local=float2(abs(p.y)-3.,s*((p.x<6.?3.:9.)-p.x));
        k=float2(.5/6.144,.25/1.536);
        at=local*k+float2(.25,other?.375:.125);
        gradX=s*float2(dx.y,-dx.x);
        gradY=s*float2(dy.y,-dy.x);
        if(abs(local.x)<3.) receive=1.-smoothstep(.011,.021,abs(height-.847));
    } else if(prison && abs(height-.987)<.029 && abs(p.x-3.3)<.645 && abs(p.y+.85)<1.74) {
        k=float2(.125,.25);
        at=(p.xy-float2(2.3,-2.85))*k+float2(.5,0.);
        receive=1.-smoothstep(.008,.029,abs(height-.987));
    } else if(Origin.w==0. && abs(height-.85)<.065 && p.x>36.9 && p.x<46.98 && abs(p.y)<2.9) {
        k=float2(.5/12.,.5/6.);
        at=(p.xy-float2(35.,-3.))*k+float2(0.,.5);
        receive=1.-smoothstep(.024,.065,abs(height-.85));
    }
    [branch] if(receive>0.)
        shade=Contact.SampleGrad(RockNormalSampler,at,gradX*k,gradY*k).a*receive*flat;
}
// Occlusion from the same furniture and piers as the running level.
// Accumulated grit feathers outwards from the contact footprint.
[branch] if(!stairs && !cliff && !guard && abs(p.y)>17.95 && height<.167 && flat>.07) {
    float2 sheet=(p.xy+float2(6.,40.))/float2(60.,80.);
    float3 shadows=Residence.SampleGrad(RockNormalSampler,saturate(sheet),dx.xy/float2(60.,80.),dy.xy/float2(60.,80.)).rgb;
    float amount=(court?shadows.g:prison?shadows.b:shadows.r)*(1.-smoothstep(.041,.167,height));
    shade=max(shade,amount*(.37+.63*flat));
    float soil=smoothstep(.03,.44,amount)*saturate(.22+.67*cloud+.33*fleck+.16*grit);
    col*=lerp(1.,float3(.63,.49,.37),soil);
    Rough+=.132*soil;
}
// Add near-field shadow to direct light, including the broad, unshadowed
// bounce emitters. Do not let their highlights wash out contact points.
// Both heels describe arcs about the same pivot as the live rig.
if(cliff && abs(height-.48)<.016 && flat>.68) {
    float2 a=yard.xy-float2(-.62,8.);
    float2 sn=sin(Soles.xy),cs=cos(Soles.xy);
    // Bind-space sole centres, right then left. The right foot is set back.
    float2 lateral=cs*a.x+sn*a.y-float2(-.176,.186);
    float2 along=-sn*a.x+cs*a.y+float2(.019,.141);
    float2 lift=Soles.zw;
    float2 d=lateral*lateral*109.+along*along*34.;
    float2 foot=exp2(-d)*(.69-.41*lift);
    shade=max(shade,max(foot.x,foot.y)+.105*exp2(-8.1*dot(a,a)));
    // Follow the animated point of contact. A narrow umbra sits under
    // the corner, with a softer falloff beneath the raised metal.
    float2 delta=a-DragPoint.xy;
    float2 axis=DragPoint.zw;
    float2 local=float2(dot(delta,axis),dot(delta,float2(-axis.y,axis.x)));
    float2 seat=local/float2(.041,.018);
    float2 broad=(local-float2(.032,0.))/float2(.153,.065);
    float pressed=.56*exp2(-dot(seat,seat))+.31*exp2(-dot(broad,broad));
    shade=max(shade,pressed*dot(axis,axis));
    // This small mask is centred on the watchman's feet in deck space.
    // Break the pale line at checks in the wood and leave the joints dark.
    [branch] if(id==33 && abs(height-.48)<.003 && all(abs(a)<1.27) && px<.018) {
        float score=DragWear.SampleLevel(RockNormalSampler,a/2.56+.5,0.).r;
        float fibres=f.n(a*float2(287.,72.)+.4*cloud);
        float tear=f.n(a*float2(27.,16.)+.34*fibres);
        float exposed=score*smoothstep(.19,.71,.61*tear+.39*fibres);
        exposed*=1.-smoothstep(.005,.018,px);
        col+=float3(.144,.081,.036)*exposed*(.61+.59*fibres);
        Rough=lerp(Rough,.79,exposed);
        Spec*=1.-.31*exposed;
    }
}
float occluded=1.-.91*saturate(pow(saturate(shade-.004),.72)*1.43);
Occlusion*=occluded;
col*=occluded*lerp(.39,1.,ao);
Spec*=occluded;
Rough=saturate(Rough+.21*shade+.084*cavity);
Bump=normalize(float3(slope,1.));
if(!stairs && !prison && id!=57 && id!=51) {
    // High oblique morning light passes through the traceried southern windows.
    float2 screen=p.xy+float2(.28,-.93)*p.z;
    float u=frac((screen.x-.21*screen.y)/6.)*6.-3.;
    float v=screen.y;
    float lancet=abs(u)-1.46+.14*max(0.,v-2.);
    float penumbra=.024+.116*smoothstep(-11.,7.,v);
    float cut=1.-smoothstep(-penumbra,penumbra,lancet);
    float bar=1.-smoothstep(.019,.061+penumbra,abs(abs(u)-.532));
    float2 lead=abs(frac(float2(1.86*u+.72*v,1.86*u-.72*v))-.5);
    float grille=smoothstep(.406,.5,max(lead.x,lead.y))*(1.-smoothstep(.014,.09,px));
    float mask=cut*(1.-.62*bar)*(1.-.32*grille)*smoothstep(-10.,-6.,v)
              *(1.-smoothstep(court?3.:-1.,court?7.:3.,v));
    float3 glass=lerp(float3(.43,.62,.93),float3(1.,.64,.39),smoothstep(1.,1.48,abs(u)));
    float incidence=saturate(dot(N,float3(.21,-.68,.69)));
    Glow+=col*glass*mask*(.065+Daylight*.71)*incidence*ao;
}
if(stairs && id==55) {
    float lip=1.-smoothstep(.033,.22,abs(frac(3.*p.x+.5)-.5));
    float verge=abs(abs(p.y)-15.);
    col*=1.-.41*smoothstep(1.8,2.94,verge);
    Glow+=col*float3(.055,.073,.083)*(.48+lip+.39*saturate(N.z))*ao;
}
if((cliff || guard) && yard.y>0. && id<79)
    Glow+=col*float3(.064,.091,.138)*(.29+.71*flat)*smoothstep(.0,4.,yard.y)*ao;
Glow+=col*float3(.029,.034,.044)*ao*(prison?.68:1.+.37*Daylight);
return saturate(col);
