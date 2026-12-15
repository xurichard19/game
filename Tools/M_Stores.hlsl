// Standalone surface for the four reusable gallery assets. UV0 is metric
// and follows the object. No dependency on the room, sky or player.
int id=(int)round(Finish.x);
float3 tint=pow(max(.003,Paint.rgb),2.2);
float ao=saturate(Finish.y);
float2 uv=Coord;
float2 dx=ddx(uv),dy=ddy(uv);
float footprint=max(length(dx),length(dy));
float fine=1.-smoothstep(.00036,.0016,footprint);
float2 grainUV=uv*float2(1.48,2.55)+float2(.49,.57)*Batch;
float2 gx=dx*float2(1.48,2.55),gy=dy*float2(1.48,2.55);
float brush=SteelColor.SampleGrad(SteelColorSampler,grainUV,gx,gy).g;
float2 brushed=SteelNormalDX.SampleGrad(SteelNormalDXSampler,grainUV,gx,gy).rg*2.-1.;
float polish=SteelRoughness.SampleGrad(SteelNormalDXSampler,grainUV,gx,gy).r;
float2 pat=uv*2.18+float2(.11,.54)+float2(.624,.41)*Batch;
float3 aged=PatinaColor.SampleGrad(SteelColorSampler,pat,dx*2.18,dy*2.18).rgb;
float3 worn=PatinaARM.SampleGrad(SteelNormalDXSampler,pat,dx*2.18,dy*2.18).rgb;
float2 n=PatinaNormal.SampleGrad(SteelNormalDXSampler,pat,dx*2.18,dy*2.18).rg*2.-1.;
float scar=smoothstep(.67,.96,worn.g+abs(n.y)*.48);
float2 seed=frac(floor(uv*1490.)*float2(.1027,.1271));
float2 grit=frac((seed.x+seed.y+1.)*(seed.xy*36.33+seed.yx*41.17))-.5;
float2 slope=float2(0.,0.);
Metal=.03;
Spec=.37;
Rough=.57;
Glow=0.;
Occlusion=ao*(.81+.19*worn.r);
if(id==82 || id==83)
{
    bool bare=id==83;
    tint*=clamp(.22+2.17*brush+aged.g*.86,.53,1.28);
    tint=lerp(tint,float3(.29,.288,.28),scar*(bare?.035:.059));
    Metal=bare?.81:.48;
    Spec=bare?.31:.205;
    Rough=clamp((bare?.16:.264)+polish*.38+.1*worn.g,.245,.67);
    slope=brushed*(bare?.21:.14)+n*.145+fine*.023*grit;
}
else if(id==84 || id==85)
{
    // A little batch variation on the moulded shells. Standalone meshes
    // use their authored colour even without any instance data.
    float shell=id==84?smoothstep(.09,.24,max(Paint.r,Paint.g)):0.;
    tint=lerp(tint,lerp(float3(.056,.061,.043),float3(.148,.113,.068),smoothstep(.58,.92,Batch)),
              .78*shell*smoothstep(.29,.6,Batch));
    Spec=.21;
    tint*=clamp(.72+brush*.78+aged.r*.36,.67,1.23);
    Rough=clamp(.40+.31*polish+worn.g*.105+grit.y*.09*fine,.41,.78);
    slope=n*.13+grit*fine*.28;
    if(id==85)
    {
        // Tiny raised diamonds fade out smoothly in the overview.
        float2 weave=(uv.xx+float2(1,-1)*uv.yy)*3125.;
        slope+=float2(sin(weave.x)+sin(weave.y),sin(weave.x)-sin(weave.y))*.17*fine;
        tint*=1.-.13*(cos(weave.x)+cos(weave.y))*fine;
        Rough+=.06;
    }
}
else
{
    Spec=.22;
    tint*=.82+.18*worn.r;
}
Bump=normalize(float3(slope,1.));
return tint*(.21+.79*ao*ao);
