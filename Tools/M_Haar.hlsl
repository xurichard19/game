// A bank of haar is an ellipsoid clipped by the actual scene. The hull supplies
// the back depth, so the same ray works inside the bank and from the heights.
Density=0.;
[branch] if(Paint.b>.5) {
    // Distance to the rising plume in a frame sheared downwind. The exit
    // face of the hull sets the upper limit of the view ray.
    float3 origin=(Observer-Hub)*.01+float3(2.,-1.,5.5);
    float3 dir=normalize(Pos-Observer);
    float2 wind=float2(.38,-.19);
    float2 slope=dir.xy-dir.z*wind;
    float2 from=origin.xy-origin.z*wind;
    float inv=rcp(max(.003,dot(slope,slope)));
    float t=-dot(slope,from)*inv;
    float3 local=origin+dir*t;
    float h=local.z;
    if(h<=0. || h>=11. || t<=0.) return 0.;
    float rise=TimeSec*.96-h;
    float seed=Hub.x*.016+Hub.y*.019;
    float2 curl=float2(sin(rise*1.61+seed),cos(rise*1.15-seed));
    float spread=.108+.155*h;
    float2 offset=(local.xy-wind*h*(1.-exp(-h*.56))-.056*h*curl)/spread;
    float3 scroll=float3(offset*.043+seed,rise*.081);
    float grain=Cloud.SampleLevel(CloudSampler,scroll,0).r;
    float vapor=Cloud.SampleLevel(CloudSampler,scroll*2.36+.07*grain,0).r;
    float mass=exp(-dot(offset,offset)*1.26)*(.16+.84*smoothstep(.77,.98,.66*grain+.34*vapor));
    float limit=length(Pos-Observer)*.01*saturate(Depth/max(Surface,1.));
    float visible=smoothstep(-spread,spread,limit-t)*(1.-smoothstep(177.,255.,t));
    Density=Paint.r*mass*visible*(1.-smoothstep(1.,10.5,h))*smoothstep(0.,.25,h);
    return lerp(float3(.33,.329,.308),float3(.073,.091,.105),Moonlight);
}
float3 extent=Range.xxy*100.;
float3 eye=(Observer-Hub)/extent, delta=(Pos-Observer)/extent;
float farT=length(delta);
float3 ray=delta/max(farT,.0001);
float centre=-dot(eye,ray);
float3 closest=eye+ray*centre;
float chord2=1.-dot(closest,closest);
float halfSpan=sqrt(saturate(chord2));
float enter=max(0.,centre-halfSpan);
float leave=min(centre+halfSpan,farT*saturate(Depth/max(Surface,1.)));
[branch] if (leave<=enter) return 0.;

// Integrate the smooth density profile over the visible part of the chord.
// Shear the fine wisps faster than the body of the bank.
float span=leave-enter;
float mid=(enter+leave)*.5;
float mass=span*(chord2-(mid-centre)*(mid-centre)-span*span/12.);
float3 p=(Hub+(eye+ray*mid)*extent)*.01;
float3 q=(p+TimeSec*float3(.43,-.23,.035))*float3(.006,.006,.010);
float curl=Cloud.SampleLevel(CloudSampler,q,0).r;
float detail=Cloud.SampleLevel(CloudSampler,q*2.63+.16*curl+TimeSec*.002,0).r;
float fringe=Cloud.SampleLevel(CloudSampler,q*float3(4.3,4.3,6.8)+.17*detail+TimeSec*.004,0).r;
// Shape64 is monochrome. Most of its samples fall between .8 and .96.
float wisp=smoothstep(.79,.99,.58*curl+.29*detail+.13*fringe);
float density=.22+1.14*wisp*wisp;
float nearFade=smoothstep(12.,68.,length(p-Observer*.01));
// The upper layer breaks against the towers. Its lower fringe stays thin at
// street level, where a dense slab would obscure the church doorway.
float upper=smoothstep(64.,106.,Hub.z*.01);
float lifted=smoothstep(9600.,15100.,Observer.z);
float tau=mass*Paint.r*density*nearFade*lerp(.77+.49*lifted,lerp(.24,1.39,lifted),upper);
Density=1.-exp2(-tau*lerp(1.36,1.27,Moonlight));
float light=.85+.18*wisp+.15*(eye.z+ray.z*mid);
// Forward scattering gives a silver edge to backlit fog.
float3 toLight=lerp(float3(.945,.151,.291),float3(-.807,.359,.469),Moonlight);
float phase=saturate(dot(toLight,normalize(delta*extent)));
float3 scatter=lerp(float3(.235,.273,.296),float3(.061,.10,.113),Moonlight);
return scatter*light+lerp(float3(.168,.119,.072),float3(.044,.063,.067),Moonlight)*phase*phase*phase;
