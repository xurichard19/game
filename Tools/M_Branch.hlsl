// Alpha coverage is preserved at each mip in the branch atlas.
float4 pine=Needles.Sample(NeedlesSampler,Coord);
float3 p=Position*.01;
Coverage=pine.a;
Rough=.86;
Spec=.13;
float3 tip=float3(.68,.91,.84);
float light=.85+.1*sin(p.x*.56+p.y*.44+p.z*.82)+.1*cos(p.z*.53);
float2 tilt=(Coord-.5)*float2(.69,.47);
LeafNormal=normalize(float3(tilt.x,tilt.y,.89));
return pine.rgb*tip*light;
