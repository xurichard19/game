// RG is pigment and slope. The depth pass blends the fine and coarse
// coverage masks in BA. Large pixels see gently varying pigment.
// Attenuate narrow ridges when a pixel covers several hairs across UV0.
float footprint=2048.*fwidth(Coord.x);
float fine=1.-smoothstep(6.,28.,footprint);
float tip=smoothstep(.43,1.,Coord.y);
float light=clamp(Finish.y,.26,1.);
float lock=1.-saturate(Finish.x-4.);
float outer=smoothstep(4.,5.,floor(Coord.x*8.));
float ridge=lerp(.48,Strand.b,fine);
float tone=lerp(.45,Strand.r,.47+.53*fine);
// Between resolved fibres the undercoat is visible, with narrow grooves
// instead of pinholes. Taper the contrast before those lines alias.
float resolved=1.-smoothstep(1.6,9.,footprint);
tone=saturate(tone+resolved*(.54*(Strand.r-.45)+.41*(Strand.b-.48)));
float across=frac(Coord.x*8.)*2.-1.;
float roll=.17*across+(.22+.85*fine)*(Strand.g-.5);
Bump=normalize(float3(roll*lock,0.,1.));

// Suppress the bright band across a whole ribbon. Let individual raised
// hairs catch a narrow thread of cooler light over the dark undercoat.
float sheen=saturate(1.-1.65*abs(LookTS.y+.13));
sheen*=sheen*(.23+.77*ridge);
float value=(.29+1.83*tone)*(1.-.37*outer);
float3 dye=Paint.rgb*lerp(1.,value,lock);
dye*=lerp(float3(.82,.97,1.11),float3(1.03,1.04,1.04),tip);
dye+=float3(.003,.004,.0055)*lock*sheen;
Rough=.71-.09*ridge-.04*sheen+.055*(1.-fine)+.03*tip;
Spec=.105+.071*ridge+.017*sheen;
AO=light;
return saturate(dye*(.76+.24*light));
