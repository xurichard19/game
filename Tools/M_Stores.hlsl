// Shared surface for the gallery assets and the knight's gauntlets.
// UV0 follows the object. Placed props retain their standard finish.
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
bool harness=id>=87 && id<=92;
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
else if(harness)
{
    // Workshop UVs are in metres. Keep even the broadest stains on the
    // moving plates as the wrist turns and the camera moves through town.
    float exposed=smoothstep(.24,.94,ao);
    float mottle=clamp((aged.g-.06)*5.2+(brush-.30)*1.42,-.24,.31);
    if(id==89 || id==92)
    {
        // Cordovan darkens at the seams and burnishes at the knuckles.
        bool wool=id==92;
        tint*=.85+mottle+.19*exposed+.13*fine*grit.y;
        Metal=wool?0.:.04;
        Spec=wool?.22:.32;
        Rough=(wool?.79:.64-.16*exposed)+.17*(worn.g-.68);
        slope=n*.49+brushed*.28+grit*fine*.17;
        if(wool)
        {
            // Crossed wool yarns disappear before they can alias in motion.
            float weave=1.-smoothstep(.00016,.00043,footprint);
            float2 thread=uv*float2(8310.,9630.);
            tint*=1.+.088*weave*(cos(thread.x)+cos(thread.y));
            slope+=.15*weave*sin(thread);
        }
    }
    else
    {
        bool latten=id==88,mail=id==90,edge=id==91;
        // Reuse ValeKnight's atlas of cut depths, lips and rubbed patches.
        // The 1:2 atlas needs half the vertical frequency for a round dent.
        float2 scale=float2(1.4,.7);
        float2 st=uv*scale+float2(.541,-.517);
        float3 scores=Scores.SampleGrad(ScoresSampler,st,dx*scale,dy*scale).rgb;
        scores*=mail?.16:latten?.43:1.;
        float cut=saturate(1.18*scores.r);
        float bare=saturate(scores.g+.43*scores.b);
        // Oxide collects in the overlaps and in the scan's roughest pits.
        // Rolled plate edges and brass rivets are rubbed clean more often.
        float pits=smoothstep(.733,.868,worn.g+.36*abs(n.y)-.13*mottle+.07*fine*grit.x);
        float dirt=saturate(.75*(1.-exposed)+pits*(edge?.24:latten?.42:.74))*(1.-bare);
        float3 oxide=lerp(float3(.026,.017,.012),float3(.144,.072,.03),saturate(.5+2.*mottle));
        float3 bright=latten?float3(.78,.48,.16):float3(.62,.59,.53);
        tint=lerp(tint*(1.+mottle),oxide,.89*dirt);
        tint=lerp(lerp(tint,bright,bare),float3(.013,.01,.007),cut);
        Metal=.94-.77*dirt;
        Spec=.39;
        float base=edge?.225:mail?.415:.343;
        Rough=clamp(base+.36*(polish-.47)+.13*(worn.g-.68)+.42*dirt+.16*cut-.15*bare,.18,.91);
        slope=(brushed*.43+n*.56+fine*grit*.046)*(edge?.54:1.);
        slope+=float2(.176,-.176)*(scores.g-cut);
    }
}
else
{
    Spec=.22;
    tint*=.82+.18*worn.r;
}
// First-person meshes sit inside the capsule and receive no self shadow.
// Soften the fluorescent strip reflection and keep an unlit edge at dusk.
if(ViewLighting>.5 && harness)
{
    // Smooth plate normals carry a cool sky reflection across the flutes.
    // Inside, leave the highlights to the room's actual ceiling strips.
    float strip=saturate(ViewLighting-1.);
    float3 normal=normalize(mul(float3(slope,1.),Parameters.TangentToWorld));
    float sky=smoothstep(-.18,.53,reflect(-EyeVector,normal).z);
    float rim=1.-saturate(dot(normal,EyeVector));
    float fill=.058+Metal*(.11*sky+.18*rim*rim);
    Glow=tint*ao*float3(.67,.82,1.)*fill*(1.-strip);
    tint*=lerp(1.,.37-.056*Metal,strip);
    Spec*=lerp(1.,.42,strip);
    Rough=min(.94,Rough+.08*strip);
}
else if(ViewLighting>.5)
{
    float strip=saturate(ViewLighting-1.);
    float3 face=cross(ddx(Pos),ddy(Pos));
    float rim=1.-saturate(abs(dot(face,EyeVector))*rsqrt(max(dot(face,face),1.e-14)));
    Glow=tint*ao*float3(.66,.82,1.)*(.081+.21*rim*rim)*(1.-strip);
    tint*=lerp(1.,id==86?.63:.37,strip);
    Spec*=lerp(1.,.39,strip);
    Rough=min(.94,Rough+.10*strip);
    slope*=.81;
}
Bump=normalize(float3(slope,1.));
return tint*(.21+.79*ao*ao);
