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
else if(id==95)
{
    // Polished black enamel. Break up the specular lobe with the fine
    // brushed grain, keeping the large curved reflections continuous.
    float exposed=smoothstep(.66,.98,ao);
    float wear=scar*exposed;
    tint*=clamp(.72+.64*brush+.32*aged.g,.72,1.18);
    tint=lerp(tint,float3(.19,.195,.20),.071*wear);
    Metal=.68+.11*wear;
    Spec=.52;
    Rough=clamp(.158+.173*polish+.04*worn.g+.028*grit.x*fine-.04*wear,.192,.36);
    slope=brushed*.077+n*.062+fine*.02*grit;
}
else if(id==96)
{
    // Fine-ground steel. The broad satin planes keep softer reflections
    // than the narrow bright facets. Fade the grain at display distance.
    float bright=smoothstep(.53,.85,Paint.g);
    float lines=sin(uv.x*12880.+1.6*brush)*(1.-smoothstep(.00012,.00054,footprint));
    tint*=clamp(.75+.66*brush+.05*aged.g+.029*lines,.72,1.16);
    tint*=ViewLighting<.5?.48:.89;
    Metal=.90;
    Spec=.47;
    Rough=clamp(.297+.16*polish-.104*bright+.024*lines+.044*fine*grit.x,.21,.47);
    slope=brushed*float2(.155,.06)+n*.052+float2(.035*lines,0.)+fine*.021*grit;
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
else if(id==94)
{
    // Satin bronze. Keep the large planes quiet, the edges warmer and the
    // pores dark. Filter the fine parallel tool marks as they recede.
    float facing=saturate(abs(dot(Parameters.TangentToWorld[2],EyeVector)));
    float glancing=(1.-facing)*(1.-facing);
    float grain=saturate(.64*brush+.36*polish);
    float abrasion=smoothstep(.68,.98,ao)*scar;
    float tool=sin(uv.y*10670.+2.1*brush)*(1.-smoothstep(.00016,.0005,footprint));
    tint*=clamp(.77+.5*grain+.37*aged.g+.014*tool,.77,1.23);
    tint=lerp(tint,float3(.61,.46,.29),.14*abrasion+.052*glancing);
    Metal=.63+.17*abrasion;
    Spec=.38;
    Rough=clamp(.266+.24*polish+.054*worn.g-.069*abrasion+.041*fine*grit.x,.25,.59);
    slope=brushed*.132+n*.112+fine*.053*grit+float2(0.,.019*tool);
}
else if(id==93)
{
    // Dark coated glass. The dished face reflects the overhead strip in the
    // storeroom and the cold horizon outside as the wrist changes angle.
    float3 viewNormal=normalize(Parameters.TangentToWorld[2]);
    float3 reflected=reflect(-EyeVector,viewNormal);
    float facing=saturate(abs(dot(viewNormal,EyeVector)));
    float grazing=pow(1.-facing,3.);
    float indoor=ViewLighting<.5?1.:saturate(ViewLighting-1.);
    float band=1.-smoothstep(.023,.102,abs(reflected.z-.49));
    float horizon=smoothstep(-.075,.27,reflected.z);
    float3 sheen=lerp(float3(.039,.142,.21),float3(.172,.061,.138),smoothstep(.08,.45,1.-facing));
    tint=lerp(tint*.66,sheen,.14+.39*grazing);
    Glow=ao*(sheen*(.028+.14*horizon+.38*grazing)+float3(.185,.229,.25)*band*indoor);
    Metal=.36;
    Spec=.61;
    Rough=.128+.049*polish;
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
        tint*=.82+mottle+.20*exposed+.16*fine*grit.y;
        Metal=wool?0.:.04;
        Spec=wool?.22:.32;
        Rough=(wool?.79:.65-.21*exposed)+.17*(worn.g-.68);
        slope=n*.48+brushed*.24+grit*fine*.19;
        if(wool)
        {
            tint*=float3(.63,.71,.74);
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
    tint*=lerp(1.,.35-.068*Metal,strip);
    Spec*=lerp(1.,.42,strip);
    Rough=min(.94,Rough+.08*strip);
}
else if(ViewLighting>.5 && id!=93)
{
    float strip=saturate(ViewLighting-1.);
    // HandShade is in the same centimetre space as the sculpts. Its
    // strengths follow the fingers, fading while the glove is in flight.
    float3 wrap=(Sculpt-float3(.25,HandShade.x,HandShade.y-.32))*float3(.205,.15,.213);
    float3 cup=(Sculpt-float3(0.,2.4,-7.6))*float3(.235,.145,.16);
    float3 palm=(Sculpt-float3(-.15,-14.2,-1.9))*float3(.19,.165,.135);
    float shade=.68*HandShade.z*(1.-smoothstep(.34,1.18,dot(wrap,wrap)))
               +.56*HandShade.w*(1.-smoothstep(.18,1.28,dot(cup,cup)))
               +.42*step(1.,HandShade.x)*(1.-smoothstep(.43,1.43,dot(palm,palm)));
    if(HandShade.x<0.)
    {
        float3 contact=(Sculpt-float3(0.,HandShade.yz))*float3(.21,.151,.138);
        shade=.49*HandShade.w*(1.-smoothstep(.26,1.25,dot(contact,contact)));
        // Break up the long white reflection across the graphite flats.
        if(id==95) Rough+=.052*strip;
    }
    ao*=1.-shade;
    Occlusion*=1.-shade;
    Spec*=1.-.68*shade;
    float3 face=cross(ddx(Pos),ddy(Pos));
    float rim=1.-saturate(abs(dot(face,EyeVector))*rsqrt(max(dot(face,face),1.e-14)));
    Glow=tint*ao*float3(.66,.82,1.)*(.081+.21*rim*rim)*(1.-strip);
    tint*=lerp(1.,id==86?.63:id==94?.40:id==95?.51:id==96?.31:.37,strip);
    Spec*=lerp(1.,id==94?.61:id==95?.85:id==96?.72:.39,strip);
    Rough=min(.94,Rough+(id==94?.043:id==95?.014:id==96?.026:.10)*strip);
    slope*=.81;
}
if(id==95 || id==96)
{
    // Keep the broad reflection of the room or the sky on the metal
    // between the narrow highlights supplied by the local lights.
    float3 normal=normalize(mul(float3(slope,1.),Parameters.TangentToWorld));
    float3 reflected=reflect(-EyeVector,normal);
    float indoor=ViewLighting<.5?1.:saturate(ViewLighting-1.);
    float horizon=smoothstep(-.19,.54,reflected.z);
    float band=1.-smoothstep(.012,.18,abs(reflected.z-.69));
    float rim=1.-saturate(abs(dot(normal,EyeVector)));
    float3 light=lerp(float3(.53,.71,.89),float3(.91,.97,1.),indoor);
    float strength=id==96?.054+.084*rim*rim:.017+.043*rim*rim;
    Glow+=ao*ao*light*strength*lerp(horizon,.34*horizon+1.32*band,indoor);
}
Bump=normalize(float3(slope,1.));
if(harness && Curl.r+Curl.g>.03)
{
    // Morph offsets turn the finger plates independently of the base
    // tangent frame. Let the highlights follow those changing planes.
    float3 bent=cross(ddy(Pos),ddx(Pos));
    bent*=rsqrt(max(dot(bent,bent),1.e-16));
    if(dot(bent,EyeVector)<0.) bent=-bent;
    float3 local=mul(Parameters.TangentToWorld,bent);
    float gain=smoothstep(.03,.68,Curl.r+Curl.g)*smoothstep(.012,.48,1.-local.z);
    Bump=normalize(lerp(Bump,local+float3(slope*.56,0.),.86*gain));
}
return tint*(.21+.79*ao*ao);
