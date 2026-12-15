// Conifers.py builds three rows per spray. Workshop flips UV.y on export,
// leaving V=1 on the branch and V=0 at the free end of the shoot.
float3 p=Pos*.01;
float tip=saturate(1.-Coord.y);
float3 delta=(Pos-Observer)*.01;
float fade=1.-smoothstep(24.*24.,49.*49.,dot(delta,delta));
[branch] if(fade*tip<=0.) return float3(0.,0.,0.);
// A pressure front crosses several trees before dying back. Shoots flex in
// gusts, with much smaller, faster lift at their free ends near the walker.
float gust=dot(p.xy,float2(-.34,.18))+TimeSec*1.16;
float swell=.62+.38*sin(.41*gust+.09*p.z);
float push=swell*(.37+sin(gust+.12*p.z));
float flick=sin(dot(p,float3(.79,-.94,.58))+TimeSec*3.13)*tip*fade;
return fade*tip*tip*float3(3.14*push,-1.67*push+.43*flick,.86*push-.65*flick);
