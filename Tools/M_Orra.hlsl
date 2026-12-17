// BTK3. Finish and baked visibility are independent of vertex dye.
// Use church-local coordinates so the painted light stays fixed across bays.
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
#ifndef BLACKTHORN_KEEP
// Inverse of the two surveyed frames in Orra.h. Painted light, shrine
// accents and tide marks are authored in unscaled architectural metres.
if(Origin.w<.5) p=float3(p.y,-p.x,p.z)/float3(.85,.90,.80);
#endif
float2 uv=Coord;
float2 ux=ddx(uv),uy=ddy(uv);
float px=max(length(ddx(p)),length(ddy(p)));
float ao=clamp(Finish.y,.04,1.);
float3 normal=Parameters.TangentToWorld[2];
#ifndef BLACKTHORN_KEEP
if(Origin.w<.5) normal.xy=float2(normal.y,-normal.x);
#endif
// Follow gravity on walls. Project into XY across the horizontal ledges,
// flagstones and treads so neither lichen nor moisture smears along them.
float flat=smoothstep(.48,.87,abs(normal.z));
float2 wallUV=lerp(float2(p.x+.87*p.y,p.z),p.xy,flat);
float2 wallDx=ddx(wallUV),wallDy=ddy(wallUV);
#ifdef BLACKTHORN_KEEP
// Stair light and wear follow the actual floor even along the sloping runs.
bool stairs=Origin.w<-.5;
float grade=clamp((p.x-6.)*.5,0.,9.);
bool tomb=Origin.w>.5 && Origin.w<1.5 || (Origin.w< -1.5 && grade>3.);
float height=p.z-(stairs?(Origin.w< -1.5?-grade:grade):0.);
#else
bool tomb=Origin.w>.5;
float grade=p.y>3.25 ? clamp(20.+p.x*.5,9.,18.) : clamp((-p.x-2.)*.5,0.,9.);
float height=p.z-(tomb && p.x<0. ? grade : 0.);
#endif
float2 q=p.xy+float2(.63,-.82)*p.z;
float age=f.n(q*.69);
float bloom=f.n(q*4.27+.26*age);
float detail=1.-smoothstep(.003,.034,px);
float fine=(f.n(q*55.)-.5)*detail;
float3 tint=pow(max(.005,Paint.rgb),2.2);
float3 col=tint;
float2 slope=0.;
Occlusion=ao;
Rough=.59;
Spec=.30;
Metal=0.;
Glow=0.;
[branch] if(id==57 || id==23 || id==42) {
    // Ripples, seeds and variations of thickness in coloured pot metal glass.
    float stria=f.n(uv*float2(17.,2.2)+.34*bloom);
    float seed=f.n(uv*78.);
    float clear=.69+.32*stria+.37*bloom+.52*fine-.53*smoothstep(.83,.99,seed)*detail;
    float3 blue=lerp(float3(.38,.66,1.06),float3(1.09,.98,.91),Daylight);
    float3 enamel=lerp(tint,dot(tint,float3(.24,.65,.11)).xxx,.135);
    float wave=f.n(uv*float2(37.,23.)+.6*bloom);
    Glow=(.004+enamel)*blue*clear*(.31+Daylight*1.17)*(.43+.57*ao)*(.51+.76*wave);
    Spec=.12;
    Rough=.24;
    slope=.055*(float2(stria,bloom)-.5);
    col*=.24;
#ifdef BLACKTHORN_KEEP
} else if(id==61) {
    float heat=.61+.22*sin(dot(p,float3(19,45,37))+TimeSec*3.4)+.15*bloom;
    Glow=tint*float3(4.3,2.1,.55)*heat;
    Rough=.85;
    col*=.14;
#endif
} else if(id==51) {
    // The flame tip breathes slowly. The surrounding pool of light stays steady.
    float pulse=.95+.05*sin(5.1*TimeSec+dot(p.xy,float2(2.,-1.5)));
    Glow=float3(12.,4.35,1.03)*pulse;
} else if(id==52) {
    Glow=tint*float3(.43,1.06,1.14)*(.82+.09*sin(TimeSec*.87+.53*p.z));
    Rough=.21;
} else if(id==53) {
    col*=.8+.26*bloom;
    Glow=tint*float3(.13,.04,.008)*ao;
    Rough=.39;
} else if(id==33) {
    const float2 rate=float2(.545,.407);
    float3 wood=BeamColor.SampleGrad(RockColorSampler,uv*rate,ux*rate,uy*rate).rgb;
    float2 arm=BeamARM.SampleGrad(RockNormalSampler,uv*rate,ux*rate,uy*rate).rg;
    slope=BeamNormal.SampleGrad(RockNormalSampler,uv*rate,ux*rate,uy*rate).rg*1.55-.775;
    float grain=(f.n(uv*float2(4.9,173.)+bloom*.13)-.5)*detail;
    col*=clamp(.19+float3(10.9,13.8,18.4)*wood,.16,2.55)*(1.+.38*grain+.3*fine);
    col+=float3(.035,.019,.011)*smoothstep(.58,.93,bloom+.34*grain);
    Occlusion*=.18+.82*arm.x;
    Rough=.18+.52*arm.y+.13*fine;
    slope.y+=grain*.077;
} else if(id==25 || id==34 || id==38 || id==35 || id==59) {
    float oxide=smoothstep(.51,.92,bloom+.37*fine+.68*(1.-ao));
    col=lerp(tint*(.75+.44*age+.58*fine),float3(.048,.041,.034),oxide*.64);
    Metal=.81-.44*oxide;
    Rough=.26+.26*oxide+.063*fine;
    Spec=.45;
    slope=float2(fine,bloom-.5)*.078;
    if(id==59) {
        float patina=smoothstep(.64,.96,.56*bloom+.25*age+.75*(1.-ao)+.35*fine);
        col=lerp(col,float3(.038,.078,.066),patina*.84);
        Rough+=patina*.15;
        Metal=lerp(.7,.18,patina);
    }
} else if(id==56 || id==36 || id==44) {
    float2 atlas=uv*1.38;
    float linen=Twill.SampleGrad(TwillSampler,atlas,ux*1.38,uy*1.38).r;
    float wear=smoothstep(.61,.95,.61*age+.42*bloom+.23*fine);
    float arabesque=sin(uv.x*15.7+2.5*sin(uv.y*9.4))*sin(uv.y*12.57);
    col*=.59+.72*linen+.16*arabesque+.34*fine;
    col=lerp(col,float3(.128,.076,.052),.32*wear);
    Rough=.86;
    Spec=.19;
    slope=(float2(linen,bloom)-.5)*.17;
} else {
    // Dressed stone, polished along the procession and pitted high in the vault.
    bool marble=id==58;
    bool floorStone=id==55 || id==43 || (marble && p.z<.1);
    float2 st=uv*(floorStone?.53:.69);
    float2 a=ux*(floorStone?.53:.69),b=uy*(floorStone?.53:.69);
    float3 rock=RockColor.SampleGrad(RockColorSampler,st,a,b).rgb;
    float2 relief=RockNormal.SampleGrad(RockNormalSampler,st,a,b).rg*2.-1.;
    float3 mineral=StrataColor.SampleGrad(RockColorSampler,st*1.73,a*1.73,b*1.73).rgb;
    float2 striation=StrataNormal.SampleGrad(RockNormalSampler,st*1.73,a*1.73,b*1.73).rg*2.-1.;
    float grain=clamp(dot(rock,float3(8.7,17.1,3.2)),.22,1.82);
    float body=clamp(dot(mineral,float3(1.38,4.05,.57)),.19,2.1);
    float soot=smoothstep(.66,.99,.63*age+.5*bloom+.74*(1.-ao));
    float polish=floorStone?smoothstep(.15,.88,.7*age+.45*bloom):0.;
    col*=lerp(grain,body,.38)*(.83+.36*bloom+.43*fine)*(1.-.47*soot);
    Rough=floorStone?.48-.22*polish+.09*fine:.68+.14*bloom+.08*fine;
    slope=(relief*.69+striation*.49)*(1.-.7*polish);
    // Processional routes polish the marble. Hairline veins run beneath
    // its surface, while dirty joints and the unworn edges stay matte.
    if(marble) {
        float2 veinUV=uv*float2(1.72,2.9)+float2(17.51,11.72)*tint.r;
        float cloud=f.n(veinUV+.43*age+.29*striation);
        float fissure=abs(cloud+.24*(bloom-.5)+.075*fine+.056*(body-.65)-.48);
        float veins=(1.-smoothstep(.002,.041,fissure))*.13+(1.-smoothstep(.015,.14,fissure))*.076;
        col=tint*(.58+.142*cloud+.16*age+.129*grain+.10*body+.14*fine-veins);
        slope=(relief*.34+striation*.19)*(.94-.36*polish);
        float walkers=1.-smoothstep(.95,3.85,abs(p.y)+.52*bloom);
        Rough=floorStone?.42-.13*walkers+.09*(grain-.8)+.068*fine:.42+.165*bloom;
    }
    float base=1.-smoothstep(.08,1.21+.72*age,height);
    float vertical=1.-abs(normal.z);
    float tide=f.n(wallUV*float2(1.36,.48)+.26*bloom);
    float drip=lerp(f.n(wallUV*float2(11.8,.57)+.08*age),bloom,flat);
    float ledge=saturate(.5*(1.-ao)+.47*base+.5*vertical);
    float dirt=smoothstep(.6,1.02,.36*age+.34*bloom+.27*drip+.17*fine+.35*ledge+.56*(1.-ao));
    col*=lerp(1.,float3(.47,.392,.315),dirt);
    Rough+=.13*dirt;
    [branch] if(tomb) {
        // Tide marks run along the foot of the wall, where the damp
        // penetrates the mortar. Vertical seepage joins them from above.
        float2 axis=wallUV*.284+float2(.082,.3);
        float3 lichen=LichenColor.SampleGrad(RockColorSampler,axis,wallDx*.284,wallDy*.284).rgb;
        float2 crust=LichenNormal.SampleGrad(RockNormalSampler,axis,wallDx*.284,wallDy*.284).rg*2.-1.;
        float spot=f.n(q*17.9+.47*bloom);
        float stain=.32*tide+.19*age+.17*bloom+.20*drip+.19*spot+.09*fine;
        float damp=saturate(.31*base+.35*vertical+.43*(1.-ao)+.38*stain);
        float deposit=stain+.31*damp+.12*base+.15*(1.-ao);
        // Avoid staining the burial cloth and keep the centre of the
        // path clear. Away from the monument, growth creeps up the piers.
#ifdef BLACKTHORN_KEEP
        float shrine=0.;
        float edge=stairs?smoothstep(1.2,2.9,abs(abs(p.y)-15.)):smoothstep(2.8,6.,abs(p.y));
#else
        float shrine=1.-smoothstep(2.,3.9,length((p.xy-float2(26,0))*float2(.78,1.)));
        float edge=p.x<0.?smoothstep(1.28,2.36,abs(p.y)):smoothstep(4.4,9.8,abs(p.y));
#endif
        float porous=lerp(.26+.63*edge,1.,smoothstep(.1,.62,vertical))*(1.-.82*shrine);
        float mould=smoothstep(.636,.895,deposit)*porous;
        float black=smoothstep(.79,1.,deposit);
        float salt=(1.-smoothstep(.004,.043,abs(deposit-.699)))*porous*spot;
        float3 colonies=clamp(lichen*float3(.43,.88,.26),.007,.18);
        colonies=lerp(colonies,float3(.042,.067,.013)*(.31+1.45*spot),.51);
        col=lerp(col,colonies*(1.-.68*black),mould*.91);
        col+=float3(.07,.062,.042)*salt;
        slope+=crust*(.38*mould+.28*salt);
        slope.y+=mould*fine*.26;
        float film=smoothstep(.35,.9,drip+.35*age)*damp;
        Rough=lerp(Rough,.29,film*(1.-.58*mould));
        col*=1.-.34*film;
        Glow+=col*float3(.048,.066,.039)*porous*ao;
    }
}
Bump=normalize(float3(slope,1.));
#ifdef BLACKTHORN_KEEP
// Narrow pools of filtered light match the six-metre bays. Centreline
// treads take a little more reflected light than their damp edges.
if(!stairs && !tomb && id!=57 && id!=51) {
    float2 screen=float2(p.x+p.z*.41,p.y-p.z*.83);
    float u=frac(screen.x/6.)*6.-3.;
    float v=abs(screen.y);
    float slit=1.-smoothstep(.86,1.21,abs(u)+.053*max(0.,6.-v));
    float lozenge=dot(abs(frac(screen*float2(1.8,1.44))-.5),float2(1.,1.));
    float glass=1.-.75*smoothstep(.39,.5,lozenge)*(1.-smoothstep(.5,.61,lozenge));
    float pool=slit*glass*smoothstep(1.,6.,v)*(1.-smoothstep(9.,11.,v));
    Glow+=col*pool*float3(.69,.86,1.)*ao*(.016+Daylight*.31)*saturate(normal.z+.19);
}
if(stairs && id==55) {
    float lip=1.-smoothstep(.02,.18,abs(frac(3.*p.x+.5)-.5));
    Glow+=col*float3(.05,.071,.081)*(.36+lip+.38*saturate(normal.z))*ao;
}
Glow+=col*float3(.026,.033,.044)*ao*(tomb?.69:1.+.35*Daylight);
#else
// A soft fall of light under the south clerestory. The lead shadows and
// the fine colour breakup cross the carpet, flags, pillars and stalls.
[branch] if(!tomb && p.z<14. && id!=57 && id!=51) {
    float2 screen=float2(p.x-.28*p.y-.17*p.z,p.y+.68*p.z);
    float x=frac((screen.x-5.)/20.)*20.-10.;
    float y=screen.y;
    float t=x-1.48*round(x/1.48);
    float border=max(abs(x)-2.16,abs(t)-.63);
    border=max(border,max(-y-9.,y-5.1+2.4*t*t+.16*x*x));
    float pool=1.-smoothstep(-.19,.19,border);
    float lead=length(frac(float2(t*.7+y*.28,t*.7-y*.28))-.5);
    float3 jewel=lerp(float3(.5,.55,.61),float3(1.,.91,.77),smoothstep(.19,.35,lead));
    jewel=lerp(jewel,float3(.38,.29,.18),smoothstep(.44,.61,lead)*.62);
    float incidence=saturate(dot(normal,float3(-.15,-.65,.74)));
    Glow+=col*jewel*pool*(.14+.84*incidence)*(.028+.32*Daylight)*ao;
}
// Soft, cool return from the vaults. No exterior weather response.
Glow+=col*float3(.022,.024,.026)*ao*(tomb?.82:1.07+.39*Daylight);
// Worn leading edges take more of the bounce from the crypt. Use the
// actual 1/3 metre tread pitch so the highlights are stable on the move.
if(tomb && p.x<0.) {
    float lip=smoothstep(.74,.99,frac((p.x+32.)*3.));
    float wear=(1.-smoothstep(1.,2.3,abs(p.y)))*(.58+.42*bloom);
    float tread=(p.x>=-32. && p.x< -2. && id==55)?lip*wear:0.;
    Glow+=col*float3(.053,.068,.084)*ao*(.69+.64*saturate(normal.z)+1.24*tread);
}
#endif
return saturate(col);
