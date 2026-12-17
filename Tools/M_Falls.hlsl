// R selects a curtain, thin veil, spray card or foam patch. G scales opacity,
// B phases the individual streams. Vertex alpha measures the fraction fallen.
struct Rill
{
    // Value and local gradient in a single four-corner interpolation. Keeping
    // the slope lets the elongated ribs break up highlights without a normal map.
    float3 grain(float2 p)
    {
        uint2 i=asuint(int2(floor(p)));
        uint a=0x9e3779b1u,b=0x51a54e6du;
        uint4 h=(i.x*a+i.y*b)+uint4(0u,a,b,a+b);
        h=(h^(h>>16))*0x7feb352du;
        h=(h^(h>>15))*0x846ca68bu;
        float4 r=float4(h)*(1./4294967296.);
        float2 t=frac(p),s=t*t*(3.-2.*t);
        float2 row=lerp(r.xz,r.yw,s.x);
        float2 slope=float2(lerp(r.y-r.x,r.w-r.z,s.y),row.y-row.x);
        return float3(lerp(row.x,row.y,s.y)-.5,6.*t*(1.-t)*slope);
    }
} stream;

float2 uv=FlowUV;
float t=Seconds,seed=Paint.b;
float gap=max(0.,(RockDepth-SheetDepth)*.01);
float2 screenWidth=fwidth(uv);
float3 n=normalize(Parameters.TangentToWorld[2].xyz);
n=dot(n,Eye)<0.?-n:n;
float3 snow=float3(.72,.805,.82);
float3 green=float3(.062,.168,.189);

[branch] if(Paint.r>.63)
{
    // Surface foam. Domains travel radially away from the impact and lose
    // coherence where the plume entrains fragments of the surrounding water.
    float2 p=(uv-.5)*2.;
    float radius=length(p);
    float2 outflow=p/max(.082,radius);
    float2 q=p*2.12+seed*18.;
    float3 lobe=stream.grain(q+float2(-.39,.25)*t);
    float3 eddy=stream.grain(q.yx*2.64+.55*lobe.x+float2(-.75,-.37)*t);
    float surge=radius-.29*t+.11*lobe.x+.06*eddy.x;
    float2 front=float2(surge*6.1,7.4*dot(p,float2(.87,-.49)))+.87*eddy.x;
    float3 boil=stream.grain(front+seed*29.);
    float fine=1.-smoothstep(.009,.03,max(screenWidth.x,screenWidth.y));
    float3 froth=fine*stream.grain(front.yx*2.91+.78*boil.x+t*float2(.62,-.24));
    float r=radius+.27*lobe.x+.13*eddy.x;
    float crest=.5+.37*boil.x+.27*eddy.x+.46*froth.x;
    float lace=smoothstep(.23,.76,crest+.52*(.5-r));
    float broken=smoothstep(.09,.41,crest-.25*r);
    float edge=(1.-smoothstep(.3,.94,r))*(1.-smoothstep(.8,.995,radius));
    float centre=1.-smoothstep(.06,.41,r);
    Density=Paint.g*smoothstep(0.,.027,gap)*edge*lerp(.82*broken,.96,centre);
    float2 slope=.32*eddy.yz+.17*froth.yz+outflow*boil.y*.23;
    SurfaceNormal=normalize(float3(slope,1.));
    Reflectance=.29;
    SurfaceRoughness=.27+.41*lace;
    return lerp(green,snow,lace)*(.91+.33*lobe.x);
}

[branch] if(Paint.r>.37)
{
    // Spray expands and drifts as it rises. The soft depth intersection keeps
    // mist from cutting a straight line across the wet stone and river.
    float y=saturate(uv.y);
    float2 p=float2(uv.x*2.-1.,y);
    float3 q=float3(p*float2(.35,.42)+seed*8.,seed*.87)+t*float3(-.019,-.071,.033);
    float body=Cloud.SampleLevel(CloudSampler,q,0.).r;
    float torn=Cloud.SampleLevel(CloudSampler,q*2.67+.21*body+float3(.02,-.026,-.071)*t,0.).r;
    float fringe=Cloud.SampleLevel(CloudSampler,q.yzx*7.33+.06*torn,0.).r;
    float billow=smoothstep(.64,1.,.62*body+.31*torn+.07*fringe);
    float shift=.19*(body-.69)+.085*sin(3.8*y-.87*t+seed*18.);
    float width=.78+.21*smoothstep(.0,.38,y);
    float envelope=1.-smoothstep(.037,width,abs(p.x-shift*y));
    envelope*=smoothstep(0.,.088,y)*(1.-smoothstep(.16,1.,y+.23*(1.-billow)));
    envelope*=1.-smoothstep(.84,.997,abs(p.x));
    float closeUp=smoothstep(.25,2.35,SheetDepth*.01);
    Density=Paint.g*closeUp*smoothstep(.0,1.42,gap)*envelope*(.14+.56*billow);
    SurfaceNormal=normalize(float3(.34*n.xy,1.+.16*n.z));
    Reflectance=.025;
    SurfaceRoughness=.97;
    return snow*(.61+.25*billow);
}

// UV.y is signed arc length from the lip in metres. Inverse the free-fall
// equation to move a packet faster and stretch it as it drops. Above the
// lip the headrace carries it at the constant approach speed.
float veil=step(.12,Paint.r);
float y=uv.y;
float v0=3.62+1.36*seed;
float elapsed=2.*y/(sqrt(v0*v0+19.62*max(0.,y))+v0);
float run=elapsed-t;
float air=smoothstep(-.33,3.81,y);
float fall=saturate(FallFraction);
float scatter=smoothstep(.012,.76,fall);
float loose=lerp(.18,.91,scatter)+.16*veil;
float width=lerp(1.,.32,veil);
float x=(uv.x-.5)*width+seed*4.24;
// Stable channels form at the broken lip. Water passing over each channel
// breaks into ribbons and then a spray of much finer, faster droplets.
float3 groove=stream.grain(float2(x*6.84,elapsed*.61+seed*11.93));
float3 pulse=stream.grain(float2(x*5.29,1.58*run+.59*groove.x));
float3 fold=stream.grain(float2(x*10.81+.48*pulse.x,.129*y+1.19*run+.69*groove.x));
float broad=x+(.025+.094*loose)*pulse.x+.032*groove.x+.045*fold.x;
float3 strand=stream.grain(float2(17.1*broad+.58*groove.x,3.57*run+.79*pulse.x));
float3 twist=stream.grain(float2(41.7*broad+.66*strand.x,5.19*run+.73*strand.x+.029*t));
// Air entrained at the lip billows out of the faster-moving core. Use
// arc length as well as travel time here. Otherwise acceleration stretches
// every cluster into a long vertical streak near the foot of a tall drop.
float2 patchUV=float2(broad*7.86,.362*y+.89*run-.83*t)+.64*float2(fold.x,pulse.x);
float2x2 turn=float2x2(.867,-.498,.498,.867);
float3 eddy=stream.grain(mul(turn,patchUV));
float3 curl=stream.grain(patchUV*2.39+.78*eddy.x+float2(.08,-.22)*t);
float2 strandUV=patchUV*4.73+.93*curl.x+.54*eddy.x;
float3 froth=stream.grain(mul(turn,strandUV)+seed);
float span=max(screenWidth.x*width,.056*screenWidth.y);
float sharp=1.-smoothstep(.006,.023,span);
float nearDetail=1.-smoothstep(.0023,.011,span);
float2 braid=float2(84.*broad+.73*twist.x+.64*froth.x,6.15*run+.67*strand.x+.63*eddy.x+.047*t);
float3 thread=sharp*stream.grain(braid);
float3 fleck=nearDetail*stream.grain(strandUV*2.72+.96*froth.x+.83*twist.x);
// Each misty pocket has a bright leading edge and a darker hollow.
float clump=.91*eddy.x+.64*curl.x+.43*froth.x+.29*fleck.x;
float burst=smoothstep(-.22,.38,clump+.27*strand.x);
float ribbon=.46*groove.x+.54*strand.x+.32*twist.x+.36*thread.x+.25*pulse.x;
float filigree=smoothstep(-.27,.29,ribbon+.48*fold.x+.36*clump);
float impact=smoothstep(.73,1.,fall);
float mixAir=air*(.35+.58*scatter);
float raw=lerp(filigree,burst,mixAir*.81);
float sheet=lerp(.94,.16,air)*(1.-.63*veil);
float cover=lerp(sheet,.948,raw)*lerp(1.,.66+.34*filigree,air);
float border=min(uv.x,1.-uv.x);
float notch=.095+.169*groove.x+.13*pulse.x+.114*fold.x+.074*twist.x+.048*thread.x;
float fringe=(.05+.15*loose)*air;
float rim=smoothstep(-.046,.058+fringe,border-notch*(.38+.67*air)+.13*clump*mixAir);
float limit=smoothstep(.0,.049,border);
// Torn-off drops keep their outward momentum in the dimmer margins.
float flung=(uv.x-.5)*(1.-.34*scatter);
float2 grainUV=float2(flung*width*132.+seed*27.,y*2.88+4.*run-.7*t);
float3 beads=stream.grain(grainUV+1.37*froth.x+.48*strand.x);
float drops=smoothstep(.205,.47,beads.x+.36*clump+.32*fleck.x)*sharp;
float splinter=air*(1.-rim)*drops;
cover=limit*(cover*rim+.76*splinter);
float foam=saturate(.12+.48*air+.055*impact+.12*veil+.36*ribbon+.46*clump+.33*fold.x+.44*splinter);
float3 clear=lerp(float3(.014,.047,.061),green,.29+.19*air);
float3 tint=lerp(clear,snow,foam)*(.74+.33*strand.x+.16*twist.x+.21*thread.x+.36*froth.x);
float3 side=normalize(cross(n,abs(n.z)<.93?float3(0.,0.,1.):float3(1.,0.,0.)));
float3 axis=cross(side,n);
float2 wave=.29*strand.yz+.19*twist.yz+.18*thread.yz+.12*fleck.yz+.23*froth.yz+.27*curl.yz;
SurfaceNormal=normalize(n+side*wave.x+axis*wave.y*(.93-.22*air)+float3(0.,0.,.4*foam*air));
Reflectance=.255+.061*foam;
SurfaceRoughness=.091+.46*foam+.14*impact;
Density=Paint.g*cover*smoothstep(.0,lerp(.076,.39,air),gap)
    *(.97-.31*veil-.13*scatter+.09*impact);
return tint;
