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
float2 uv=Coord;
float2 ux=ddx(uv),uy=ddy(uv);
float px=max(length(ddx(p)),length(ddy(p)));
float ao=clamp(Finish.y,.04,1.);
float3 normal=Parameters.TangentToWorld[2];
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
    float3 enamel=lerp(tint,dot(tint,float3(.24,.65,.11)).xxx,.065);
    float wave=f.n(uv*float2(37.,23.)+.6*bloom);
    Glow=(.004+enamel)*blue*clear*(.47+Daylight*1.13)*(.43+.57*ao)*(.51+.76*wave);
    Rough=.24;
    slope=.055*(float2(stria,bloom)-.5);
    col*=.24;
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
} else if(id==25 || id==34 || id==38 || id==35) {
    float oxide=smoothstep(.51,.92,bloom+.37*fine+.68*(1.-ao));
    col=lerp(tint*(.75+.44*age+.58*fine),float3(.048,.041,.034),oxide*.64);
    Metal=.81-.44*oxide;
    Rough=.26+.26*oxide+.063*fine;
    Spec=.45;
    slope=float2(fine,bloom-.5)*.078;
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
    bool floorStone=id==55 || id==43;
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
    if(Origin.w>.5) {
        float damp=(1.-smoothstep(.17,1.4,p.z))*smoothstep(.26,.94,age+.24*bloom);
        col*=1.-.4*damp;
        Rough=lerp(Rough,.26,damp);
    }
}
Bump=normalize(float3(slope,1.));
// A soft fall of light under the south clerestory. The lead shadows and
// the fine colour breakup cross the carpet, flags, pillars and stalls.
[branch] if(Origin.w<.5 && p.z<13. && id!=57 && id!=51) {
    float2 screen=float2(p.x-.28*p.y-.17*p.z,p.y+.68*p.z);
    float x=frac((screen.x-4.)/16.)*16.-8.;
    float y=screen.y;
    float t=x-1.48*round(x/1.48);
    float border=max(abs(x)-2.16,abs(t)-.63);
    border=max(border,max(-y-9.,y-5.1+2.4*t*t+.16*x*x));
    float pool=1.-smoothstep(-.19,.19,border);
    float lead=length(frac(float2(t*.7+y*.28,t*.7-y*.28))-.5);
    float3 jewel=lerp(float3(.14,.43,.93),float3(.68,.83,1.),smoothstep(.19,.35,lead));
    jewel=lerp(jewel,float3(.82,.29,.17),smoothstep(.44,.61,lead)*.62);
    float incidence=saturate(dot(normal,float3(-.15,-.65,.74)));
    Glow+=col*jewel*pool*(.14+.84*incidence)*(.15+.61*Daylight)*ao;
}
// Soft, cool return from the vaults. No exterior weather response.
Glow+=col*float3(.019,.023,.027)*ao*(Origin.w>.5?.62:1.1+.23*Daylight);
// Worn leading edges take more of the bounce from the crypt. Use the
// actual 1/3 metre tread pitch so the highlights are stable on the move.
if(Origin.w>.5 && p.x<0.) {
    float lip=smoothstep(.74,.99,frac((p.x+32.)*3.));
    float wear=(1.-smoothstep(1.,2.3,abs(p.y)))*(.58+.42*bloom);
    float tread=(p.x>=-32. && p.x< -2. && id==55)?lip*wear:0.;
    Glow+=col*float3(.053,.068,.084)*ao*(.69+.64*saturate(normal.z)+1.24*tread);
}
return saturate(col);
