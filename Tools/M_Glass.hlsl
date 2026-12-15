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
    float phase=dot(floor(p.xy),float2(1.17,3.71));
    float variation=.92+.057*sin(p.z*52.+p.y*24.)+.048*sin(TimeSec*6.+phase);
    return float3(1.,.44,.126)*variation*(.62+4.83*spot*spot);
}
// A tapered rain streak covers a fraction of a pixel. The exposed leading
// edge picks up the sky, fading to a dimmer tail in the direction of fall.
if(abs(Style.x-29.)<.45)
    return Paint.rgb*lerp(lerp(float3(.74,.55,.32),float3(.089,.138,.224),Moonlight),float3(.42,.52,.6),Overcast);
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
