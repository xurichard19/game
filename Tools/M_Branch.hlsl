// Alpha coverage is preserved at each mip in the branch atlas.
float4 pine=Needles.Sample(NeedlesSampler,Coord);
float3 p=Position*.01;
Coverage=pine.a;
Rough=.86;
Spec=.13;
// Older needles bronze in the lee of a branch. Retain a lighter, more
// olive flush on the ends of the new growth, varying across each crown.
float2 wave=sin(float2(dot(p,float3(.49,.38,.71)),dot(p,float3(.14,-.18,.39))));
float shelter=.5+.24*wave.x+.26*wave.y;
float age=saturate(Coord.y-.31*wave.y);
float3 tip=lerp(float3(1.06,1.21,.83),float3(.89,.75,.61),age);
float light=.75+.39*shelter;
float2 tilt=(Coord-.5)*float2(.69,.47);
LeafNormal=normalize(float3(tilt+wave*.17,.84));
return pine.rgb*tip*light;
