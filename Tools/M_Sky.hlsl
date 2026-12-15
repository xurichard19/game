// Both fixed skies share a photographed cloud dome. Directions match the light in Grounds.cpp.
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
float split=pow(saturate(dot(v,normalize(float3(.77,.62,.30)))),6.);
float3 drift=Storm.SampleLevel(StormSampler,float2(.382+angle*.195+.000095*TimeSec,.502-pitch*.426),0).rgb;
float silver=pow(saturate(dot(drift,float3(.23,.67,.1))*1.44),1.74);
float3 highSky=float3(.10,.167,.31)*(.36+silver*5.1)+float3(.38,.42,.51)*silver*silver;
// A darker band of cloud over the western ridge frames the gold lights of the keep.
float hill=1.-smoothstep(36.,120.,length(Observer.xy*.01-float2(-61.,-191.)));
float broken=saturate(silver*.73+veil*.25+.33*dot(cloud-rain,float3(.22,.68,.1)));
float3 edge=float3(.033,.064,.104)+float3(.225,.32,.47)*broken+
            float3(.94,1.04,1.12)*pow(broken,4.);
highSky=lerp(highSky,edge,hill);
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
    float basin=smoothstep(.06,.39,craters);
    float limb=sqrt(saturate(1.-dot(disc,disc)));
    night+=halo*(1.-smoothstep(.014,.0154,d))*(.69+1.27*basin+.54*limb)*(.65+.35*veil);
    return lerp(night,highSky*lerp(.57,.66,hill),split);
}
float3 sun=normalize(float3(-.535,-.845,.113));
float d=length(v-sun);
float3 sky=grey*float3(.41,.595,.81);
float3 morning=lerp(float3(.42,.36,.319),sky,smoothstep(-.071,.21,v.z));
morning+=float3(.28,.122,.044)*haze*(.52+l);
morning+=float3(1.,.44,.124)*(.29+1.72*l)*exp(-d*3.7);
morning+=float3(1.,.59,.258)*(.75+1.67*veil)*exp(-d*17.);
morning+=float3(9.,6.9,3.8)*(1.-smoothstep(.011,.0138,d))*(.33+.67*veil);
float3 pewter=lerp(morning,highSky*1.53,.45*split);
float silverLining=pow(saturate(dot(v,normalize(float3(1.,.05,.31)))),8.);
return lerp(pewter,dot(pewter,float3(.23,.67,.10)).xxx,.44)+float3(.38,.44,.51)*silverLining*(.21+veil);
