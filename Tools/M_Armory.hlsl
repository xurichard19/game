// Institutional finishes. BTK3 colours are sRGB, positions in UV0 are in metres.
int id=(int)round(Finish.x);
float ao=saturate(Finish.y);
float3 tint=pow(max(Paint.rgb,.003),2.2);
float2 uv=Coord;
float2 dx=ddx(uv),dy=ddy(uv);
float footprint=max(length(dx),length(dy));
float fine=1.-smoothstep(.0006,.003,footprint);
float2 seed=frac(floor(uv*525.)*float2(.1031,.1030));
float dust=(frac((seed.x+seed.y+1.)*(seed.x*33.33+seed.y*41.17))-.5)*fine;
float2 q=uv*float2(.79,-.79)+float2(.227,.473);
float2 scuff=RockNormal.SampleGrad(RockNormalSampler,q,dx*.79,dy*.79).rg*2.-1.;
float mineral=RockColor.SampleGrad(RockColorSampler,q,dx*.79,dy*.79).g;
float dirt=saturate(mineral*12.5);
float2 st=uv*float2(.43,-.43);
float wash=LimeColor.SampleGrad(LimeColorSampler,st,dx*.43,dy*.43).g;
float2 flake=LimeNormal.SampleGrad(LimeNormalSampler,st,dx*.43,dy*.43).rg*2.-1.;
float mottling=clamp(wash*1.9,.13,1.38);
Occlusion=ao;
Spec=.33;
Metal=.03;
Rough=.58;
float2 slope=dust*.052;
Glow=0.;
if(id==73 || id==75)
{
    Glow=tint*(id==73?2.8:.28);
    Bump=float3(0,0,1);
    Rough=.25;
    return .075*tint;
}
if(id==80)
{
    // Use the scan's relative brightness to keep the concrete cool grey.
    float2 tile=uv*.43;
    float3 aggregate=FloorColor.SampleGrad(RockColorSampler,tile,.43*dx,.43*dy).rgb;
    float3 wear=FloorARM.SampleGrad(RockNormalSampler,tile,.43*dx,.43*dy).rgb;
    float2 finishSlope=FloorNormal.SampleGrad(RockNormalSampler,tile,.43*dx,.43*dy).rg*2.-1.;
    float grey=dot(aggregate,float3(.35,.53,.12));
    tint*=clamp(.21+grey*13.,.19,1.29)*lerp(.65,1.,wear.r);
    Occlusion*=wear.r;
    slope+=finishSlope*.48;
    Rough=clamp(wear.g*.69+.035*scuff.x,.36,.77);
}
else if(id==79)
{
    float age=1.-smoothstep(.015,.46,uv.y+.147*scuff.x+.068*flake.y);
    tint*=clamp(.41+.48*mottling+.23*dirt,.36,1.15)*lerp(1.,float3(.59,.52,.38),age*(1.-dirt*.77));
    slope+=flake*.39+scuff*.24;
    Rough=clamp(.76+.08*wash-.15*dirt,.36,.91);
}
else if(id==81)
{
    float2 k=float2(1.21,.65);
    float3 wood=BeamColor.SampleGrad(RockColorSampler,uv*k,dx*k,dy*k).rgb;
    slope+=(BeamNormal.SampleGrad(RockNormalSampler,uv*k,dx*k,dy*k).rg*2.-1.)*.34;
    tint*=clamp(.32+wood*float3(7.6,10.,15.),.27,1.5);
    Rough=.54-.18*dirt;
}
else if(id==72)
{
    float3 yarn=Twill.SampleGrad(TwillSampler,uv*4.6,dx*4.6,dy*4.6).rgb;
    tint*=clamp(.69+yarn*2.1,.74,1.26)*(.75+.31*dirt);
    slope+=sin(uv*2050.)*.067*fine;
    Rough=.75;
    Spec=.22;
}
else if(id==70 || id==71 || id==76)
{
    // Powder coat, blued steel and oxidised perforated sheet. Break up
    // the highlights with brushed scoring and fine scattered pits.
    float scratch=sin(uv.y*4820.+1.3*sin(uv.y*194.))*fine;
    float2 panel=uv*.67+float2(.32,.191);
    float3 worn=PatinaARM.SampleGrad(RockNormalSampler,panel,dx*.67,dy*.67).rgb;
    float3 patina=PatinaColor.SampleGrad(RockColorSampler,panel,dx*.67,dy*.67).rgb;
    float2 grain=PatinaNormal.SampleGrad(RockNormalSampler,panel,dx*.67,dy*.67).rg*2.-1.;
    float abrasion=smoothstep(.26,.86,worn.g+abs(grain.x)*.65);
    Metal=id==71?.58:.075;
    Spec=id==71?.28:.15;
    Rough=clamp((id==71?.41:.52)+.105*dust+.13*(1.-dirt)+.05*scratch-.12*abrasion,.28,.82);
    tint*=clamp(.59+.14*dirt+.13*mottling+.06*dust+patina.g*1.67,.44,1.19);
    tint=lerp(tint,patina,abrasion*.28);
    Rough=clamp(Rough+.13*(worn.g-.33),.27,.85);
    Occlusion*=.65+.35*worn.r;
    slope+=grain*.27;
    if(id==70 && Paint.b>Paint.r*1.5)
    {
        // The dark enamel on the wall sign has weathered to a matte finish.
        Spec=.045;
        Rough=.86;
        Metal=0.;
    }
    slope+=scuff*.082+flake*.027+float2(0,scratch*.015);
    if(id==76)
    {
        float2 cell=(frac(uv/float2(.040,.033))-.5)*float2(.040,.033);
        float2 d=float2(max(0.,abs(cell.x)-.005),cell.y);
        float aa=max(.00012,footprint*.65);
        float relief=length(d)-.0035;
        float mask=smoothstep(-aa,aa,relief);
        float fade=1.-smoothstep(.0035,.014,footprint);
        tint*=lerp(1.,.035+.965*mask,fade);
        tint+=.15*fade*saturate(-cell.y*285.)*mask*(1.-smoothstep(.0006,.0013+aa,relief));
    }
}
else tint*=.91+.09*dirt;
Bump=normalize(float3(slope,1.));
return tint*(.13+.87*ao*ao);
