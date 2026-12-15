// All three skies share a photographed cloud dome. Directions match the light in Grounds.cpp.
float3 v=-normalize(Eye);
float angle=atan2(v.y,v.x);
float pitch=asin(clamp(v.z,-1.,1.));
float2 stormUV=float2(angle*.159154943+.70,.5-pitch*.318309886);
// Slow cloud drift. Both angular coordinates wrap at the back of the sky.
float3 rain=Storm.SampleLevel(StormSampler,stormUV+float2(.00018*TimeSec,0.),0).rgb;
float u=angle*.159154943+.55;
float2 uv=float2(frac(u),clamp(.603-max(0.,pitch-.015)*.387,.015,.603));
float3 cloud=SkyMap.SampleLevel(SkyMapSampler,uv+float2(.00026*TimeSec,0.),0).rgb;
float seam=smoothstep(0.,.04,min(uv.x,1.-uv.x));
float h=saturate(v.z);
float haze=exp(-h*5.);
float3 cover=lerp(rain,cloud,.26*seam*(1.-smoothstep(.79,1.,h)));
float l=dot(cover,float3(.22,.68,.1));
float veil=smoothstep(.025,.56,l);
float3 grey=lerp(cover,l.xxx,.73);
// The north-eastern opening between the storm fronts backlights the high church.
float split=pow(saturate(dot(v,normalize(float3(.94,.18,.32)))),6.);
// A full turn must land on the same longitude, even in the secondary layer.
float3 drift=Storm.SampleLevel(StormSampler,float2(.382+angle*.159154943+.000095*TimeSec,.502-pitch*.426),0).rgb;
float silver=pow(saturate(dot(drift,float3(.23,.67,.1))*1.44),1.74);
float3 highSky=float3(.10,.167,.31)*(.36+silver*5.1)+float3(.38,.42,.51)*silver*silver;
// A darker bank of cloud over the western ridge frames the cleft in the keep.
float hill=1.-smoothstep(36.,120.,length(Observer.xy*.01-float2(-61.,-191.)));
float broken=saturate(silver*.73+veil*.25+.33*dot(cloud-rain,float3(.22,.68,.1)));
float3 edge=float3(.033,.064,.104)+float3(.225,.32,.47)*broken+
            float3(.94,1.04,1.12)*pow(broken,4.);
highSky=lerp(highSky,edge,hill);
[branch] if(Overcast>.5)
{
    // Low strata, with a soft shaft of light through a break over the gorge.
    // Use a continuous longitude at the seam and hide the base in sea mist.
    float thin=saturate(.52*veil+.35*silver+.13*broken);
    float opening=pow(saturate(dot(v,ToLight.xyz)),9.);
    float3 strata=lerp(float3(.081,.109,.147),float3(.75,.81,.85),thin*thin);
    strata+=opening*(.22+1.74*thin*thin*thin)*float3(1.,.961,.853);
    float3 horizon=float3(.484,.555,.604)*(.6+.75*thin);
    return lerp(horizon,strata,smoothstep(-.029,.323,h+.126*(broken-.49)));
}
if (Moonlight>.5)
{
    float3 dir=ToLight.xyz;
    float d=length(v-dir);
    float3 halo=float3(.64,.83,.95);
    float3 night=(.039+grey)*float3(.031,.056,.096);
    night=lerp(float3(.012,.024,.041),night,smoothstep(-.06,.135,v.z));
    night+=halo*(.011+.071*veil)*exp(-d*4.1);
    night+=halo*(.128+.153*veil)*exp(-d*31.);
    // Mare shadows and a narrow penumbra keep the disc from reading as a point light.
    float2 disc=float2(dot(v,float3(.4064,.9137,0.)),dot(v-dir,float3(.4285,-.1906,.8832)))/.016;
    float craters=SkyMap.SampleLevel(SkyMapSampler,.33+disc*.058,0).r;
    float basin=smoothstep(.06,.39,craters);
    float limb=sqrt(saturate(1.-dot(disc,disc)));
    night+=halo*(1.-smoothstep(.014,.0154,d))*(.69+1.27*basin+.54*limb)*(.65+.35*veil);
    return lerp(night,highSky*float3(.096,.127,.17)*lerp(1.,1.22,hill),split);
}
float3 sun=ToLight.xyz;
float d=length(v-sun);
// A clear band above the horizon catches gold beneath the slate clouds.
// Vary the lit edge with both layers of cloud to keep the colour broken.
float opening=saturate(.56*veil+.44*silver);
float edgeLight=opening*opening*(1.-opening)*6.75;
float front=smoothstep(.09,.47,h+.157*(broken-.51));
float3 storm=lerp(grey*float3(.164,.242,.363),highSky*.32,.58*split);
float3 horizon=float3(.68,.35,.081)*(.64+.79*l);
float3 sky=lerp(horizon,storm,front);
float glow=exp(-d*2.9);
float3 cloudRim=float3(1.,.49,.099)*(.14+.86*glow)*edgeLight;
sky+=cloudRim*(1.-smoothstep(.2,.68,h));
// Keep the spires over the gorge silhouetted against a break in the mist.
float pass=pow(saturate(dot(v,normalize(float3(-.36,.922,.122)))),5.);
sky+=float3(1.16,.739,.335)*pass*(.26+veil)*haze;
sky+=float3(1.,.497,.083)*glow*(.16+1.31*l);
sky+=float3(1.,.66,.186)*(.53+1.51*veil)*exp(-d*13.);
sky+=float3(4.6,3.58,1.82)*(1.-smoothstep(.012,.014,d))*(.38+.62*veil);
return sky;
