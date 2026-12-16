// Solid two-sided blades. Their tint, flower flag and local visibility
// come from the workshop, without sampling any of the masonry textures.
float3 p=Pos*.01;
float light=saturate(Finish.y);
float bloom=saturate(Finish.x-30.);
float2 drift=sin(float2(dot(p.xy,float2(.31,.53))+.09*p.z,
                         dot(p.xy,float2(.83,-.16))+.16*p.z));
float age=saturate(.46+.27*drift.x+.21*drift.y+.9*(Paint.r-Paint.g));
float3 tint=max(Paint.rgb,.002);
float3 leaf=tint*tint*lerp(float3(.68,.95,.75),float3(1.33,1.06,.85),age);
leaf=lerp(leaf,tint*tint*float3(.97,.91,1.04),bloom);
// Bend the shading normal towards the sky to keep the undersides of
// narrow leaves from flipping to pure black as the viewer turns.
float3 n=Parameters.TangentToWorld[2];
BladeNormal=normalize(float3(n.xy*.58,.47+.53*abs(n.z)));
Occlusion=.24+.76*light;
Rough=.64+.23*age;
Spec=.15+.055*light;
return leaf*(.29+.77*light);
