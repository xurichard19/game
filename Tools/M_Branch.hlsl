// At grazing angles the last mips average the whole spray into one
// opaque rectangle. Keep enough texels across it to read the taper,
// even on the cheap two-triangle silhouettes on the opposite bank.
float2 dx=ddx(Coord),dy=ddy(Coord);
float k=rsqrt(max(1.,144.*max(dot(dx,dx),dot(dy,dy))));
float4 pine=Needles.SampleGrad(NeedlesSampler,Coord,dx*k,dy*k);
float3 p=Position*.01;
// Mirror the narrowed tip of the cutout after mesh reduction. Leave
// extra clearance for the outer needles at the widest shoulder.
float span=.092+.247*saturate(2.*Coord.y);
float edge=min(span-abs(Coord.x-.5),min(Coord.y,1.-Coord.y));
Coverage=pine.a*saturate(28.*edge);
Rough=.86;
Spec=.13;
// Older needles bronze in the lee of a branch. Retain a lighter, more
// olive flush on the ends of the new growth, varying across each crown.
float2 wave=sin(float2(dot(p,float3(.49,.38,.71)),dot(p,float3(.14,-.18,.39))));
float shelter=.5+.24*wave.x+.26*wave.y;
float age=saturate(Coord.y-.31*wave.y);
float3 tip=lerp(float3(1.27,1.34,.94),float3(.95,.83,.68),age);
float light=.86+.42*shelter;
float2 tilt=(Coord-.5)*float2(.78,.53);
LeafNormal=normalize(float3(tilt+wave*.26,.81));
return pine.rgb*tip*light;
