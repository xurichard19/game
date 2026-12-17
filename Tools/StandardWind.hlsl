// Four simulated control rows below the staff. Evaluate in local space
// so rings, both faces, embroidery and fringe follow the same motion.
float u=saturate((-Local.y-96.)/290.);
float s=saturate((-Local.z-37.)/507.);
float4 rows=lerp(Left,Right,saturate(.1+.61*u+.19*Seed));
float t=4.*s;
float x=dot(rows,max(0.,1.-abs(t-float4(1.,2.,3.,4.))));
// The hem lifts as it swings. Values passed to WPO are centimetres.
return TransformLocalVectorToWorld(Parameters,float3(x,.087*x,x*x/(2.*max(24.,-Local.z))));
