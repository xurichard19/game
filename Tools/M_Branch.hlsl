// Alpha coverage is preserved at each mip in the branch atlas.
float4 pine=Needles.Sample(NeedlesSampler,Coord);
float3 p=Position*.01;
Coverage=pine.a;
Rough=.86;
Spec=.13;
float shelter=.5+.25*sin(p.x*.56+p.y*.44+p.z*.82)+.25*cos(p.z*.53);
float3 tip=lerp(float3(.71,.82,.75),float3(1.09,1.18,.81),saturate(1.-Coord.y)*shelter);
float light=.78+.37*shelter;
float2 tilt=(Coord-.5)*float2(.69,.47);
LeafNormal=normalize(float3(tilt.x+.19*sin(p.y),tilt.y+.18*cos(p.x),.84));
return pine.rgb*tip*light;
