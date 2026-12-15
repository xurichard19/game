// Conifers.py builds three rows per spray. Workshop flips UV.y on export,
// leaving V=1 on the branch and V=0 at the free end of the shoot.
float3 p=Pos*.01;
float tip=saturate(1.-Coord.y);
float weight=tip*tip*(1.-smoothstep(28.,62.,length((Pos-Observer)*.01)));
float gust=dot(p.xy,float2(-.41,.26))+TimeSec*1.37;
float flutter=dot(p,float3(.91,-1.09,.76))+TimeSec*3.04;
float push=sin(gust)+.42*sin(1.71*gust+p.z*.59)+.23*sin(flutter);
return weight*float3(2.73*push,-1.59*push+.49*cos(flutter),.77*push-.58*sin(flutter));
