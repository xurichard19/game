// UV0 follows a bundle from root to tip. Alpha clips in the material
// graph so only a single atlas read is needed for the shadow pass.
float tone=Strand.r;
float ridge=Strand.b;
float tip=smoothstep(.4,1.,Coord.y);
float light=clamp(Finish.y,.26,1.);
float single=saturate(Finish.x-4.);
float3 dye=Paint.rgb*lerp(.40+1.62*tone,1.,single);
dye*=lerp(float3(1.,1.,1.),float3(1.12,1.07,.98),tip);
// A rounded cross section breaks up the flat facets of a twisted strip.
float across=frac(Coord.x*8.)*2.-1.;
float roll=.57*across+.73*(Strand.g-.5);
Bump=normalize(float3(roll*(1.-single),0.,1.));
Rough=.62-.12*tone+.052*tip;
Spec=.19+.10*ridge;
AO=light;
return saturate(dye*(.72+.28*light));
