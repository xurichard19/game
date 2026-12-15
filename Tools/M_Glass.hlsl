float3 p=Pos*.01;
if(abs(Style.x-38.)<.45)
{
    float height=saturate(Style.y);
    float body=smoothstep(0.,.24,height);
    float3 light=lerp(float3(.18,.15,.54),float3(8.7,3.85,.72),body);
    light=lerp(light,float3(2.3,.42,.036),smoothstep(.51,1.,height));
    return light*(1.+.063*sin(TimeSec*8.1)+.046*sin(TimeSec*11.3));
}
if(abs(Style.x-37.)<.45)
{
    // Opal glass, bright in the centre and sooted inside the metal cage.
    float spot=saturate(1.-2.*abs(Style.y-.46));
    float variation=.92+.057*sin(p.z*52.+p.y*24.)+.018*sin(TimeSec*6.);
    return float3(1.,.39,.072)*variation*(.94+8.1*spot*spot);
}
// A tapered rain streak covers a fraction of a pixel. The exposed leading
// edge picks up the sky, fading to a dimmer tail in the direction of fall.
if(abs(Style.x-29.)<.45)
    return Paint.rgb*lerp(float3(.59,.61,.69),float3(.22,.29,.38),saturate(Moonlight));
if(abs(Style.x-22.)<.45)
{
    // Crossed capillary ripples fade as their wavelengths fall below a pixel.
    float metres=max(length(ddx(p.xy)),length(ddy(p.xy)));
    float small=1.-smoothstep(.018,.16,metres);
    float medium=1.-smoothstep(.15,1.25,metres);
    float t=TimeSec;
    float a=sin(dot(p.xy,float2(.74,1.68))+.77*t);
    float b=cos(dot(p.xy,float2(-4.7,2.53))-.91*t+1.2*a);
    float c=sin(17.3*p.y+5.2*p.x+2.35*t+1.8*b);
    float d=cos(27.5*p.x-14.2*p.y-3.1*t+1.9*a);
    float2 slope=.009*float2(a,-.7*a)+medium*.018*float2(b,.8*b)
                +small*.012*float2(c+d,c-d);
    float3 n=normalize(float3(slope,1.));
    float3 v=normalize(Eye);
    float3 r=reflect(-v,n);
    float grazing=pow(1.-saturate(dot(n,v)),4.);

    // Vertex colour records occlusion from the quays and the five bridge arches.
    float open=saturate(Paint.g*1.46);
    float shelter=smoothstep(.05,.78,open+.48*slope.y);
    float night=saturate(Moonlight);
    float3 deep=lerp(float3(.007,.018,.021),float3(.002,.006,.011),night);
    float3 horizon=lerp(float3(.36,.312,.265),float3(.048,.083,.137),night);
    float3 zenith=lerp(float3(.08,.134,.18),float3(.009,.022,.05),night);
    float3 sky=lerp(horizon,zenith,smoothstep(.0,.6,r.z));
    float3 water=lerp(deep,sky,(.264+.62*grazing)*shelter);

    // Broad haze along the light path, interrupted by short reflections of the disk.
    float3 source=normalize(lerp(float3(-.535,-.845,.113),float3(-.517,-.828,.208),night));
    float3 tint=lerp(float3(1.,.56,.24),float3(.47,.68,1.),night);
    float2 err=float2(dot(r.xy-source.xy,float2(.847,-.532)),r.z-source.z);
    float halo=exp(-dot(err*float2(18.,9.),err));
    float spark=exp(-dot(err*float2(1980.,520.),err));
    water+=tint*lerp(.9,.31,night)*(.154*halo+spark)*shelter;
    // Broken highlights below the masonry merge into the warm shards under the lanterns.
    float edge=4.*open*(1.-open);
    float wavelet=saturate(.52*a+.32*b*medium+.29*c*small+.28*d*small);
    water+=edge*wavelet*wavelet*lerp(float3(.033,.028,.021),float3(.007,.014,.022),night);
    return max(.001,water);
}
// Dirt and uneven candle light across individual panes, without animated emissive flicker.
if (Style.x>15.5 && Style.x<16.5) return .10*pow(saturate(Paint.rgb),2.2);
if (Style.x>14.5 && Style.x<15.5) {
    float shimmer=.96+.024*sin(9.*TimeSec+p.y)+.035*sin(4.1*TimeSec+p.x);
    return shimmer*float3(26.,17.,4.)*pow(saturate(Paint.rgb),1.98);
}
float2 pane=float2(p.x+p.y,p.z);
float2 cell=floor(pane*float2(4.,3.));
float speck=frac(sin(dot(cell,float2(78.49,39.77)))*13746.);
float recess=.54+.38*sin(pane.x*1.8+.15*sin(p.z*3.))+ .08*sin(pane.x*8.+p.z);
float age=(.64+.27*speck+.09*sin(p.z*4.+2.*sin(p.x+p.y*2.)))*(.36+.76*recess);
float3 flame=pow(max(Paint.rgb,.001),float3(2.1,1.86,1.51));
// Thin lead cames divide the larger lights into lozenges, fading below a pixel.
float2 mesh=float2(pane.x*3.7+pane.y*2.1,pane.x*3.7-pane.y*2.1);
float2 leadDistance=abs(frac(mesh+.5)-.5);
float aa=clamp(length(fwidth(mesh))*.32,.002,.35);
float glass=lerp(1.,smoothstep(.031-aa,.031+aa,min(leadDistance.x,leadDistance.y)),.84*(1.-smoothstep(.06,.28,aa)));
float close=1.-smoothstep(.021,.09,length(fwidth(pane)));
return float3(3.3,1.96,.91)*flame*lerp(p.z<3.?1.27:age*glass,age*glass,close);
