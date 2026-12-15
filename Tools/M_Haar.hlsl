// A bank of haar is an ellipsoid clipped by the actual scene. The hull supplies
// the back depth, so the same ray works inside the bank and from the heights.
Density=0.;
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
// Two trilinear samples of shared 3D cloud noise break up the wisps.
float span=leave-enter;
float mid=(enter+leave)*.5;
float mass=span*(chord2-(mid-centre)*(mid-centre)-span*span/12.);
float3 p=(Hub+(eye+ray*mid)*extent)*.01;
float3 q=(p+TimeSec*float3(.43,-.23,.035))*float3(.006,.006,.010);
float curl=Cloud.SampleLevel(CloudSampler,q,0).r;
float detail=Cloud.SampleLevel(CloudSampler,q*2.63+TimeSec*.002,0).r;
// Shape64 is monochrome. Most of its samples fall between .8 and .96.
float wisp=smoothstep(.78,.99,.67*curl+.33*detail);
float density=.17+1.08*wisp*wisp;
float nearFade=smoothstep(12.,68.,length(p-Observer*.01));
// The upper layer breaks against the towers. Its lower fringe stays thin at
// street level, where a dense slab would obscure the church doorway.
float upper=smoothstep(64.,106.,Hub.z*.01);
float lifted=smoothstep(9600.,15100.,Observer.z);
float tau=mass*Paint.r*density*nearFade*lerp(.85+.54*lifted,lerp(.22,1.21,lifted),upper);
Density=1.-exp2(-tau*lerp(1.36,1.27,Moonlight));
float light=.85+.18*wisp+.15*(eye.z+ray.z*mid);
// Forward scattering gives a silver edge to backlit fog.
float3 toLight=lerp(float3(.945,.151,.291),float3(-.807,.359,.469),Moonlight);
float phase=saturate(dot(toLight,normalize(delta*extent)));
float3 scatter=lerp(float3(.235,.273,.296),float3(.061,.10,.113),Moonlight);
return scatter*light+lerp(float3(.168,.119,.072),float3(.044,.063,.067),Moonlight)*phase*phase*phase;
