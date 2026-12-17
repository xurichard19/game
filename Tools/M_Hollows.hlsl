// Bell Hollows. World projection lets the rubble, vault and floor share the
// same dipped seams. UV0 = traffic, moisture. RGB = visibility, calcite, shore.
struct Limestone
{
    float grain(float2 p)
    {
        uint2 i=asuint(int2(floor(p)));
        uint x=0x9e3779b1u, y=0x51a54e6du;
        uint4 h=(i.x*x+i.y*y)+uint4(0u,x,y,x+y);
        h=(h^(h>>16))*0x7feb352du;
        h=(h^(h>>15))*0x846ca68bu;
        float4 v=float4(h)*(1./4294967296.);
        float2 t=frac(p);
        t=t*t*(3.-2.*t);
        float2 rows=lerp(v.xz,v.yw,t.x);
        return lerp(rows.x,rows.y,t.y);
    }

    // Project both stones with explicit gradients. Rotate the finer scan
    // away from the bedding and return the slope in the original basis.
    void sampleRock(Texture2D face, Texture2D norm, Texture2D arm,
                    Texture2D shale, Texture2D pores, SamplerState repeatState,
                    float2 uv, float2 dx, float2 dy, float dark,
                    out float3 color, out float2 slope, out float2 mask)
    {
        const float2x2 twist=float2x2(.8,-.6,.6,.8);
        float2 q=mul(twist,uv)*2.37;
        float2 sx=mul(twist,dx)*2.37, sy=mul(twist,dy)*2.37;
        float3 rock=face.SampleGrad(repeatState,uv,dx,dy).rgb*float3(.66,.96,1.46);
        float3 flint=shale.SampleGrad(repeatState,q,sx,sy).rgb*float3(2.23,2.76,3.72);
        float2 cuts=norm.SampleGrad(repeatState,uv,dx,dy).rg*2.-1.;
        float2 grit=pores.SampleGrad(repeatState,q,sx,sy).rg*2.-1.;
        mask=arm.SampleGrad(repeatState,uv,dx,dy).rg;
        // Leave the broken edges of the bedding visible under the darker stone.
        float seam=saturate(dark+.54*(.92-mask.x)+.8*(flint.g-.085));
        float quiet=.85+1.85*flint.g;
        color=lerp(rock*quiet,flint*(.75+1.68*rock.g),seam);
        slope=(1.02-.47*seam)*cuts+(.39+.57*seam)*mul(grit,twist);
    }
} lime;

float3 p=Pos*.01;
float3 N=normalize(Parameters.TangentToWorld[2].xyz);
float3 dpX=ddx(p), dpY=ddy(p);
float pixel=max(length(dpX),length(dpY));
float close=1.-smoothstep(.009,.064,pixel);
float upper=smoothstep(.46,.93,N.z);
float wall=1.-smoothstep(.28,.84,abs(N.z));
float2 field=p.xy+float2(-.57,.85)*p.z;
float mass=lime.grain(field*.14)-.5;
float fault=lime.grain((p.xy+.39*p.z)*.73+.5*mass)-.5;
float grit=lime.grain(field*4.2+.19*fault)-.5;
float bed=dot(p,float3(.085,-.038,1.))+.33*mass+.055*fault;
float strike=dot(p.xy,float2(.48,.86));
float band=lime.grain(float2(.12*strike,bed*1.63))-.5;
float seam=lime.grain(float2(strike*.57+2.*fault,bed*5.65+.49*grit))-.5;
float2 trace=p.xy+float2(.028,-.019)*p.z+.034*fault;
float run=lime.grain(trace*2.46)+.34*lime.grain(trace*11.13+.13*grit)-.66;
float dark=saturate(.39-.58*mass+.52*fault-.61*band+.21*seam);
float3 st=float3(p.xy+.46*float2(mass,fault*.34),-bed)*.293;
float3 sx=ddx(st),sy=ddy(st);
float3 weight=N*N;
weight=weight*weight;
weight=max(0.,weight-.0016);
weight/=dot(weight,1.);
float3 base=0.,slope=0.;
float2 mask=0.;
float3 rock;
float2 grain,arm;
// A flat wall or floor fetches just one of the three projections.
[branch] if(weight.x>0.) {
    lime.sampleRock(StoneColor,StoneRelief,StoneARM,ShaleColor,ShaleRelief,StoneColorSampler,
                    st.yz,sx.yz,sy.yz,dark,rock,grain,arm);
    base+=weight.x*rock;
    slope+=weight.x*float3(0.,grain.x,-grain.y);
    mask+=weight.x*arm;
}
[branch] if(weight.y>0.) {
    lime.sampleRock(StoneColor,StoneRelief,StoneARM,ShaleColor,ShaleRelief,StoneColorSampler,
                    st.xz,sx.xz,sy.xz,dark,rock,grain,arm);
    base+=weight.y*rock;
    slope+=weight.y*float3(grain.x,0.,-grain.y);
    mask+=weight.y*arm;
}
[branch] if(weight.z>0.) {
    lime.sampleRock(StoneColor,StoneRelief,StoneARM,ShaleColor,ShaleRelief,StoneColorSampler,
                    st.xy,sx.xy,sy.xy,dark,rock,grain,arm);
    base+=weight.z*rock;
    slope+=weight.z*float3(grain,0.);
    mask+=weight.z*arm;
}

// Pale draperies grow under seep lines. Isolated seams cut across the
// mineral stains instead of wrapping every rock in uniform stripes.
float vein=abs(.58*seam+.81*band+.23*fault+.056*grit);
float thread=(1.-smoothstep(.005,.031,vein))*smoothstep(-.10,.18,mass+.23*fault)*close;
float deposit=smoothstep(.25,.7,run+.16*fault-.22*mass+.51*band)*wall;
float crystal=saturate(Paint.g+.69*deposit+.45*thread);
float iron=smoothstep(.16,.58,fault+.29*seam-.25*band)*(1.-crystal);
base*=float3(1.,1.,1.)+float3(.13,-.23,-.34)*iron;
base*=1.+.38*mass+.25*band+.15*close*seam+.08*grit;
base=lerp(base,base*float3(1.42,1.31,1.18)+float3(.117,.095,.071),crystal);

// Fines settle in hollows, thinning where cart wheels expose the bed.
float path=upper*smoothstep(.04,.94,Wear.x+.46*grit+.33*fault+.13*mass);
float loose=upper*smoothstep(.19,.54,.31*mass+.79*fault+.4*grit);
float scatter=saturate(.73*path+.64*loose);
[branch] if(scatter>.01) {
    const float2x2 turn=float2x2(.96,.28,-.28,.96);
    float2 uv=mul(turn,p.xy)*.675;
    float2 ax=mul(turn,dpX.xy)*.675,ay=mul(turn,dpY.xy)*.675;
    float3 gravel=GravelColor.SampleGrad(StoneColorSampler,uv,ax,ay).rgb*float3(.53,.62,.76);
    float2 relief=GravelRelief.SampleGrad(StoneColorSampler,uv,ax,ay).rg*2.-1.;
    float2 pores=GravelARM.SampleGrad(StoneColorSampler,uv,ax,ay).rg;
    float bedded=saturate(scatter+scatter*(1.-scatter)*1.54*(pores.r-.63));
    base=lerp(base,gravel*(.93+.21*grit+.44*mass),bedded);
    mask=lerp(mask,pores,bedded);
    slope=lerp(slope,float3(mul(relief,turn),0.)*(.87-.25*path),bedded);
}

float pools=smoothstep(.18,.58,-.71*mass+.43*fault+.24*grit+.75*(.84-mask.x))*upper;
float streak=wall*smoothstep(.071,.5,run-.21*mass+.24*fault+.1*band);
float wet=saturate(.09+.63*streak+.68*pools+.64*Wear.y+.85*Paint.b+.37*(.87-mask.x));
float film=smoothstep(.44,.98,wet);
float cavity=saturate(.14+.86*mask.x)*saturate(.15+.85*Paint.r);
Occlusion=cavity;
Reflectance=lerp(.31,.44,wet);
SurfaceRoughness=clamp(lerp(.16+.79*mask.g-.10*crystal,.16+.14*grit+.12*(1.-mask.x),wet),.13,.95);
// Moisture darkens sheltered fractures. The broad shape remains visible
// through the normal map and the smoothest water films.
slope*=1.-.46*film;
SurfaceNormal=normalize(N+slope-dot(slope,N)*N);
base*=lerp(1.,.54,wet)*(.48+.52*cavity);
return max(base,.002);
