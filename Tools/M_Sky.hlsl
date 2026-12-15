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
if (Moonlight>.5)
{
    float3 dir=normalize(float3(-.807,.359,.469));
    float d=length(v-dir);
    float3 halo=float3(.64,.83,.95);
    float3 night=(.055+grey*1.03)*float3(.098,.149,.177);
    night=lerp(float3(.042,.068,.084),night,smoothstep(-.06,.135,v.z));
    night+=halo*(.036+.162*veil)*exp(-d*4.1);
    night+=halo*(.21+.22*veil)*exp(-d*31.);
    // Mare shadows and a narrow penumbra keep the disc from reading as a point light.
    float2 disc=float2(dot(v,float3(.4064,.9137,0.)),dot(v-dir,float3(.4285,-.1906,.8832)))/.016;
    float craters=SkyMap.SampleLevel(SkyMapSampler,.33+disc*.058,0).r;
    float basin=smoothstep(.06,.39,craters);
    float limb=sqrt(saturate(1.-dot(disc,disc)));
    night+=halo*(1.-smoothstep(.014,.0154,d))*(.69+1.27*basin+.54*limb)*(.65+.35*veil);
    return lerp(night,highSky*lerp(.37,.49,hill),split);
}
float3 sun=normalize(float3(.945,.151,.291));
float d=length(v-sun);
float3 sky=grey*float3(.274,.383,.457);
float3 morning=lerp(float3(.26,.273,.274),sky,smoothstep(-.071,.21,v.z));
morning+=float3(.18,.116,.063)*haze*(.52+l);
morning+=float3(1.,.71,.447)*(.21+1.68*l)*exp(-d*3.5);
morning+=float3(1.,.78,.55)*(.52+1.44*veil)*exp(-d*14.);
morning+=float3(1.52,1.36,1.14)*(1.-smoothstep(.011,.0138,d))*(.33+.67*veil);
// Let the low sun catch the thin leading edge of the storm bank.
float opening=saturate(.56*veil+.44*silver);
float edgeLight=opening*opening*(1.-opening)*6.75;
float3 pewter=lerp(morning,highSky*.58,.67*split);
pewter*=.73+.33*opening;
// Sunlight comes through torn openings above the pass. Hold the brighter
// horizon above the gorge, where the openwork spires break against the sky.
float pass=pow(saturate(dot(v,normalize(float3(-.36,.922,.122)))),5.);
float3 breaks=lerp(float3(.077,.119,.158),float3(1.07,1.09,.96),pass)*(.26+veil)*haze;
float3 shaft=float3(.97,.77,.59)*exp(-d*6.8)*(.16+.63*edgeLight);
// Hold a pale slit of dawn over the gorge beneath a storm-dark ceiling.
float front=smoothstep(.075,.37,h+.123*(broken-.51));
pewter*=lerp(float3(.94,1.,1.025),float3(.33,.462,.539),front);
return lerp(pewter,dot(pewter,float3(.23,.67,.10)).xxx,.39)+breaks+shaft;
