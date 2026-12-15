// Both fixed skies share a photographed cloud dome. Directions match the light in Grounds.cpp.
float3 v=-normalize(Eye);
float angle=atan2(v.y,v.x);
float pitch=asin(clamp(v.z,-1.,1.));
float2 stormUV=float2(angle*.159154943+.70,.5-pitch*.318309886);
float3 rain=Storm.SampleLevel(StormSampler,stormUV,0).rgb;
float u=angle*.159154943+.55;
float2 uv=float2(frac(u),clamp(.603-max(0.,pitch-.015)*.387,.015,.603));
float3 cloud=SkyMap.SampleLevel(SkyMapSampler,uv,0).rgb;
float seam=smoothstep(0.,.04,min(uv.x,1.-uv.x));
float h=saturate(v.z);
float haze=exp(-h*5.);
float3 cover=lerp(rain,cloud,.26*seam*(1.-smoothstep(.79,1.,h)));
float l=dot(cover,float3(.22,.68,.1));
float veil=smoothstep(.025,.56,l);
float3 grey=lerp(cover,l.xxx,.73);
if (Moonlight>.5)
{
    float3 dir=normalize(float3(-.517,-.828,.208));
    float d=length(v-dir);
    float3 halo=float3(.54,.73,1.);
    float3 night=(.055+grey*1.03)*float3(.093,.151,.227);
    night=lerp(float3(.043,.071,.117),night,smoothstep(-.06,.135,v.z));
    night+=halo*(.036+.162*veil)*exp(-d*4.1);
    night+=halo*(.21+.22*veil)*exp(-d*31.);
    // Mare shadows and a narrow penumbra keep the disc from reading as a point light.
    float2 disc=float2(dot(v,float3(-.848,.53,0.)),v.z-dir.z)/.016;
    float craters=SkyMap.SampleLevel(SkyMapSampler,.33+disc*.058,0).r;
    night+=halo*(1.-smoothstep(.014,.0154,d))*(1.12+2.5*craters)*(.71+.29*veil);
    return night;
}
float3 sun=normalize(float3(-.535,-.845,.113));
float d=length(v-sun);
float3 sky=grey*float3(.49,.646,.87);
float3 morning=lerp(float3(.42,.36,.319),sky,smoothstep(-.071,.21,v.z));
morning+=float3(.28,.122,.044)*haze*(.52+l);
morning+=float3(1.,.44,.124)*(.29+1.72*l)*exp(-d*3.7);
morning+=float3(1.,.59,.258)*(.75+1.67*veil)*exp(-d*17.);
morning+=float3(9.,6.9,3.8)*(1.-smoothstep(.011,.0138,d))*(.33+.67*veil);
return morning;
