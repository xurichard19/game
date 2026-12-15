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
float3 p=Pos*.01-Origin.xyz;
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
float3 tint=pow(max(Paint.rgb,.005),2.2);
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
[branch] if(id==57 || id==23 || id==42) {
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
    col+=.017*(1.-oxide)*smoothstep(.26,.52,score+.13*grit);
    Metal=lerp(gilt?.86:.78,.13,oxide);
    Rough=clamp((gilt?.246:.368)+.23*arm.g+.27*oxide+.12*score+.13*grit,.23,.91);
    Spec=.39;
    Occlusion*=.27+.73*arm.r;
    slope=hammer*(.39+.61*oxide)+float2(score,grit)*.13;
} else if(id==56 || id==36 || id==44 || id==66 || id==67) {
    // Tightly woven damask, a sheared velvet field and individual gilt stitches.
    float2 st=uv*2.4;
    float cloth=Twill.SampleGrad(TwillSampler,st,ux*2.4,uy*2.4).r;
    float2 d=uv*float2(66.,74.);
    float warp=sin(d.x*6.283)*sin(d.y*6.283)*fine;
    float2 a=uv*float2(11.43,16.1);
    float knot=abs(sin(a.x+.68*sin(a.y)))*abs(sin(a.y-.49*sin(a.x)));
    float pile=(smoothstep(.42,.51,knot)-smoothstep(.58,.68,knot))*(.47+.53*mid);
    float faded=smoothstep(.57,.84,.52*age+.43*cloud+.26*fleck+.26*cavity);
    col*=.67+.84*cloth+.23*grit+.21*fleck+.155*pile+.086*warp;
    col=lerp(col,float3(.097,.056,.028),.295*faded);
    col+=sqrt(tint)*pow(rim,3.)*(id==67?.147:.043)*(.32+cloth);
    Spec=id==67?.27:.16;
    Rough=id==67?.708:.846;
    if(id==66) {
        Metal=.43;
        Rough=.39+.12*cloth;
        col*=1.17+.14*warp;
    }
    slope=float2(2.*cloth-.66+.33*warp,grit-.29*warp)*.21;
} else if(id==62 || id==63 || id==64 || id==65 || id==68 || id==69 || id==70 || id==71) {
    // The small objects need their own response to the same candlelight.
    float2 st=uv*2.15+shift;
    float2 micro=FloorNormal.SampleGrad(RockNormalSampler,st,ux*2.15,uy*2.15).rg*2.-1.;
    float speck=f.n(q*81.+cloud);
    if(id==62) {
        // Thrown stoneware. Fine wheel striations and iron pinholes in the glaze.
        float slip=sin(p.z*942.+.58*speck)*fine;
        float pits=smoothstep(.79,.96,speck+.22*grit)*mid;
        col*=.74+.39*cloud+.09*slip-.59*pits+.22*fleck;
        col+=float3(.034,.022,.01)*rim;
        Rough=.25+.16*speck+.43*pits;
        slope=micro*.23+float2(.08*grit,.049*slip);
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
        Rough=.148;
        Spec=.56;
        Metal=.26;
        col*=.58+.54*cloud;
        Glow=col*(.14+.56*rim);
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
    float verge=stairs?abs(abs(p.y)-15.):abs(p.y);
    float walkers=1.-smoothstep(stairs?.69:1.4,stairs?2.7:4.1,verge+.31*cloud);
    float polish=(flag?walkers:0.)*smoothstep(.11,.77,.61*age+.41*cloud)*ao;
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

// Match the baked masks to the receiver, never to the object on top.
// Compute derivatives before branching so the mask stays stable in motion.
float shade=0.;
[branch] if(!stairs && height<.12) {
    float2 plan=clamp(p.xy/float2(48,24)+float2(0,.5),.002,.998);
    float3 shadow=Contact.SampleGrad(RockNormalSampler,plan,dx.xy/float2(48,24),dy.xy/float2(48,24)).rgb;
    shade=(court?shadow.g:(prison?shadow.b:shadow.r))*(1.-smoothstep(.043,.12,height))*(.39+.61*flat);
} else if(!stairs && flat>.35) {
    float2 at=float2(.9,.2), k=0.;
    float receive=0.;
    [branch] if(Origin.w==0. && abs(height-.845)<.022 && abs(abs(p.y)-3.87)<.736) {
        float s=sign(p.y);
        bool reverse=p.x>22.;
        float x=reverse?p.x-27.:p.x-11.;
        bool late=x>3.;
        bool other=late==(s<0.);
        float2 local=float2(x-(late?6.:0.),p.y-s*3.87)*(reverse?-1.:1.);
        k=float2(.5/6.144,.25/1.536);
        at=local*k+float2(.25,other?.375:.125);
        if(abs(local.x)<3.) receive=1.-smoothstep(.011,.021,abs(height-.847));
    } else if(prison && abs(height-.987)<.029 && abs(p.x-3.3)<.645 && abs(p.y+.85)<1.74) {
        k=float2(.125,.25);
        at=(p.xy-float2(2.3,-2.85))*k+float2(.5,0.);
        receive=1.-smoothstep(.008,.029,abs(height-.987));
    } else if(court && abs(height-.85)<.065 && p.x>38.9 && abs(p.y)<2.9) {
        k=float2(.5/12.,.5/6.);
        at=(p.xy-float2(37.,-3.))*k+float2(0.,.5);
        receive=1.-smoothstep(.024,.065,abs(height-.85));
    }
    [branch] if(receive>0.)
        shade=Contact.SampleGrad(RockNormalSampler,at,dx.xy*k,dy.xy*k).a*receive*flat;
}
// Add near-field shadow to direct light, including the broad, unshadowed
// bounce emitters. Do not let their highlights wash out contact points.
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
Glow+=col*float3(.029,.034,.044)*ao*(prison?.68:1.+.37*Daylight);
return saturate(col);
