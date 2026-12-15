// Cut out individual leaves so that sunlight and shadows reach between the twigs.
float4 sprig=Leaves.Sample(LeavesSampler,clamp(Coord,.001,.999));
Coverage=sprig.a;
float l=dot(sprig.rgb,float3(.2126,.7152,.0722));
// A sprig contains leaves pointing in many directions. Shade it as a rounded
// cluster rather than letting a card's back face go completely black.
float2 tilt=(Coord-.5)*.63+float2(l-.2,.2-l)*.49;
LeafNormal=normalize(float3(tilt,1.));
Reflectance=.13;
SurfaceRoughness=clamp(.86-.48*l,.55,.87);
float3 colour=lerp(sprig.rgb,l.xxx,.27)*float3(.63,.93,.87);
return colour*pow(saturate(Paint.rgb)*1.275,2.05);
