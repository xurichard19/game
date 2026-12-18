// RG is pigment and slope. The depth pass blends the fine and coarse
// coverage masks in BA. Large pixels see gently varying pigment.
// Attenuate narrow ridges when a pixel covers several hairs across UV0.
float footprint=2048.*fwidth(Coord.x);
float fine=1.-smoothstep(6.,28.,footprint);
float tip=smoothstep(.43,1.,Coord.y);
float light=clamp(Finish.y,.44,1.);
float lock=1.-saturate(Finish.x-4.);
float outer=smoothstep(4.,5.,floor(Coord.x*8.));
float ridge=lerp(.48,Strand.b,fine);
float tone=lerp(.45,Strand.r,.47+.53*fine);
// Between resolved fibres the undercoat is visible, with narrow grooves
// instead of pinholes. Taper the contrast before those lines alias.
float resolved=1.-smoothstep(1.6,9.,footprint);
tone=saturate(tone+resolved*(.54*(Strand.r-.45)+.41*(Strand.b-.48)));
float across=frac(Coord.x*8.)*2.-1.;
// At saddle distance a card spans about 15-35 pixels. At that mip the
// atlas has already averaged its finest fibres. Keep a few longer ridges
// aligned with the comb, filtering each frequency before it can flicker.
float thread=Coord.x*8.+.025*sin(10.*Coord.y+floor(Coord.x*8.));
float width=fwidth(thread);
float streak=sin(thread*31.+Coord.y*3.)*(1.-smoothstep(.046,.102,width))
            +.67*sin(thread*58.-Coord.y*3.6)*(1.-smoothstep(.023,.055,width));
tone=saturate(tone+.173*streak);
float roll=.07*across+(.22+.85*fine)*(Strand.g-.5)+.14*streak;
Bump=normalize(float3(roll*lock,0.,1.));

// Suppress the bright band across a whole ribbon. Let individual raised
// hairs catch a narrow thread of cooler light over the dark undercoat.
float sheen=saturate(1.-1.65*abs(LookTS.y+.13));
sheen*=sheen*(.23+.77*ridge);
float value=(.36+1.75*tone)*(1.-.39*outer);
// A tightly packed root should read as shadow beneath the loose fibres.
float crest=floor(Coord.x*8.)==4.?1.:0.;
value*=lerp(1.,.68,crest);
float3 dye=Paint.rgb*lerp(1.,value,lock);
dye*=lerp(float3(.82,.97,1.11),float3(1.03,1.04,1.04),tip);
dye+=float3(.003,.004,.0055)*lock*sheen*(.9+.32*streak);
Rough=.71-.09*ridge-.04*sheen+.055*(1.-fine)+.03*tip;
Spec=.105+.071*ridge+.017*sheen;
AO=.25+.75*light;
// Approximate light scattered between fibres in the shadow of the top
// layer. Use the current sky tint so the fall still cools after dusk.
// In backlight, let broad filtered fibres pick up skylight through the
// top of the mane. Keep the roots dark and the surface rough.
float lifted=(.82*crest+outer)*smoothstep(.06,.72,Coord.y);
float3 fibres=float3(.013,.009,.006)*lifted*(.38+tone+.15*streak);
Scatter=lock*light*saturate(View.SkyLightColor.rgb*.54)*(dye*(.23+.09*streak)+fibres);
return saturate(dye*(.76+.24*light));
