// Bell Hollows. World projection carries the strike of the limestone across
// the shell, scree and outcrops. On the shell RGB holds visibility, mineral
// and shore, UV0 is the floor shelf and moisture. BTK3 carries pigment in
// RGB, finish 48 and baked visibility in UV1.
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

    // The dark scan has exposed bedding planes. Keep those along the dip of
    // the shell and turn the smaller fractured scan across it. A third scale
    // reads only the flaked relief, close enough for the pits to resolve.
    void sampleRock(Texture2D face, Texture2D norm, Texture2D arm,
                    Texture2D shale, Texture2D pores, SamplerState repeatState,
                    float2 uv, float2 dx, float2 dy, float dark, float drip, float fine,
                    out float3 color, out float2 slope, out float2 mask)
    {
        const float2x2 twist=float2x2(.96,-.28,.28,.96);
        float2 q=mul(twist,uv)*2.153;
        float2 sx=mul(twist,dx)*2.153, sy=mul(twist,dy)*2.153;
        float3 rock=face.SampleGrad(repeatState,q,sx,sy).rgb*float3(.72,1.,1.41);
        float2 cuts=norm.SampleGrad(repeatState,q,sx,sy).rg*2.-1.;
        mask=arm.SampleGrad(repeatState,q,sx,sy).rg;
        float3 flint=shale.SampleGrad(repeatState,uv,dx,dy).rgb*float3(2.68,3.30,4.03);
        float2 ledge=pores.SampleGrad(repeatState,uv,dx,dy).rg*2.-1.;
        // The contact shadow of each lip also cuts through the finer scan.
        float split=saturate((.068-flint.g)*19.+.52*dot(ledge,ledge));
        float seam=saturate(dark+.42*split-.57*(.93-mask.x))*(1.-.89*drip);
        color=lerp(rock*(.79+2.2*flint.g),flint*(.54+3.44*rock.g),seam);
        mask.x*=1.-split*(.18+.48*seam);
        float2 relief=mul(cuts,twist)*(.98-.44*seam);
        relief+=ledge*(.46+.86*seam);
        // Convert lateral normal components to bounded slopes, preserving
        // highlights on steep chips when two projections overlap.
        slope=relief*rsqrt(max(.29,1.-dot(relief,relief)))*(1.-.57*drip);
        [branch] if(fine>.01)
        {
            float2 pit=norm.SampleGrad(repeatState,uv.yx*12.79,dx.yx*12.79,dy.yx*12.79).gr*2.-1.;
            slope+=pit*(.53-.17*drip)*fine;
        }
    }
} lime;

float3 p=Pos*.01;
/* SURVEY_POOLS */
bool model=abs(Finish.x-48.)<.5;
// Mineral() in ValeSpeleothem gives collapsed beds a tint spread of 8/255
// and the four precipitated formations 30/255, independent of age.
float drip=model ? smoothstep(.047,.100,Paint.r-Paint.b) : 0.;
float visibility=model ? Finish.y : Paint.r;
float3 N=normalize(Parameters.TangentToWorld[2].xyz);
float3 dpX=ddx(p), dpY=ddy(p);
float pixel=max(length(dpX),length(dpY));
float close=1.-smoothstep(.009,.064,pixel);
float fine=1.-smoothstep(.003,.014,pixel);
float upper=smoothstep(.46,.93,N.z);
float wall=1.-smoothstep(.28,.84,abs(N.z));
float2 field=p.xy+float2(-.57,.85)*p.z;
float mass=lime.grain(field*.14)-.5;
float fault=lime.grain((p.xy+.39*p.z)*.73+.5*mass)-.5;
float grit=lime.grain(field*4.2+.19*fault)-.5;
// The same joint plane as FSection::Air, with short offsets either side
// of fractures. Keep the bed intact through neighbouring twenty metre tiles.
const float3 dip=float3(.117,-.067,1.);
float bed=dot(p,dip)+.21*mass+.041*fault;
float strike=dot(p.xy,float2(.48,.86));
float band=lime.grain(float2(.12*strike,bed*1.63))-.5;
float seam=lime.grain(float2(strike*.57+2.*fault,bed*5.65+.49*grit))-.5;
float2 trace=p.xy+float2(.028,-.019)*p.z+.034*fault;
float fluting=lime.grain(trace*11.13+.13*grit)-.5;
float run=lime.grain(trace*2.46)-.5+.34*fluting;
float dark=smoothstep(-.48,.46,-.09-.75*mass+.48*fault-.84*band+.24*seam);
float3 st=float3(p.xy+float2(.94*mass,.37*fault),-bed)*.184;
float3 sx=ddx(st),sy=ddy(st);
float3 weight=N*N;
weight=weight*weight;
weight=max(0.,weight-.008);
weight/=dot(weight,1.);
float3 base=0.,slope=0.;
float2 mask=0.;
float3 rock;
float2 grain,arm;
// A flat wall or floor fetches just one of the three projections.
[branch] if(weight.x>0.) {
    lime.sampleRock(StoneColor,StoneRelief,StoneARM,ShaleColor,ShaleRelief,StoneColorSampler,
                    st.yz,sx.yz,sy.yz,dark,drip,fine,rock,grain,arm);
    base+=weight.x*rock;
    slope+=weight.x*(float3(0.,grain.x,0.)-dip*grain.y);
    mask+=weight.x*arm;
}
[branch] if(weight.y>0.) {
    lime.sampleRock(StoneColor,StoneRelief,StoneARM,ShaleColor,ShaleRelief,StoneColorSampler,
                    st.xz,sx.xz,sy.xz,dark,drip,fine,rock,grain,arm);
    base+=weight.y*rock;
    slope+=weight.y*(float3(grain.x,0.,0.)-dip*grain.y);
    mask+=weight.y*arm;
}
[branch] if(weight.z>0.) {
    lime.sampleRock(StoneColor,StoneRelief,StoneARM,ShaleColor,ShaleRelief,StoneColorSampler,
                    st.xy,sx.xy,sy.xy,dark,drip,fine,rock,grain,arm);
    base+=weight.z*rock;
    slope+=weight.z*float3(grain,0.);
    mask+=weight.z*arm;
}

// Some joints dissolve, leaving a dark hollow and chipped shoulders.
// Others seal under seepage. The crust grows down the face in narrow
// flutes, crossing bedding and giving way to rust at the outer margins.
float vein=abs(.51*seam+.86*band+.18*fault+.047*grit);
float thread=(1.-smoothstep(.004,.029,vein))*smoothstep(-.05,.22,mass+.23*fault);
float joint=abs(.64*band-.36*seam+.075*grit+.18*fault+.10);
float groove=(1.-smoothstep(.009,.057,joint))*smoothstep(.03,.38,-mass+.32*grit)*(1.-drip);
float mineral=model ? drip : Paint.g;
float seep=run+.21*fault-.22*mass+.27*band;
float deposit=smoothstep(.19,.54,seep)*wall;
float crust=saturate(mineral+.76*deposit);
float crystal=saturate(crust+.51*thread*close);
float iron=smoothstep(.09,.51,fault+.27*seam-.32*band+.33*seep)*(1.-.78*crystal);
base*=float3(1.,1.,1.)+float3(.27,-.18,-.33)*iron;
base*=1.+.33*mass+.19*band+.12*close*seam+.12*grit;
// Dampen the jagged plate pattern on the smooth calcite. Keep the colour
// differences between new tips, older aprons and shadowed recesses.
float age=model ? saturate((Paint.g-.37)*4.) : .45;
float3 limeTint=float3(1.,.917,.77)*(.113+.118*age+.076*seep+.045*fluting);
base=lerp(base,base*(1.05-.39*drip)+limeTint*mask.x,crystal);
mask.x*=1.-.59*groove*close;

// Thin veneers of washed grit collect on the lowest slopes. The survey
// helps locate the shelf but should never paint an obvious walking trail.
float bank=1.-smoothstep(-.25,1.04,shore.y);
float stage=shore.x+.021*grit+.012*fluting;
float edge=bank*(1.-smoothstep(.024,.22,abs(stage)));
float fines=.33*mass+.82*fault+.43*grit+.26*edge;
float scatter=model ? 0. : upper*smoothstep(-.05,.53,fines+.12*Wear.x);
[branch] if(scatter>.01) {
    const float2x2 turn=float2x2(.96,.28,-.28,.96);
    float2 uv=mul(turn,p.xy)*.896;
    float2 ax=mul(turn,dpX.xy)*.896,ay=mul(turn,dpY.xy)*.896;
    float3 gravel=GravelColor.SampleGrad(StoneColorSampler,uv,ax,ay).rgb*float3(.54,.61,.72);
    float2 relief=GravelRelief.SampleGrad(StoneColorSampler,uv,ax,ay).rg*2.-1.;
    float2 pores=GravelARM.SampleGrad(StoneColorSampler,uv,ax,ay).rg;
    float bedded=saturate(scatter+scatter*(1.-scatter)*2.47*(pores.r-.63));
    base=lerp(base,gravel*(.93+.21*grit+.44*mass),bedded);
    mask=lerp(mask,pores,bedded);
    slope=lerp(slope,float3(mul(relief,turn),0.)*1.05,bedded);
}

// A broken mineral fringe sits just above the wet line. Let the surface
// darken below it and let water rise into finer cracks by capillary action.
float wick=stage-.12*(1.-mask.x)-.042*run;
float fringe=bank*(1.-smoothstep(.005,.038,abs(wick-.113)))*smoothstep(-.23,.27,fault+.5*grit);
base+=float3(.074,.061,.048)*fringe;
float pools=smoothstep(.18,.58,-.71*mass+.43*fault+.24*grit+.75*(.84-mask.x))*upper;
float streak=wall*smoothstep(.01,.46,seep);
float spray=model ? 0. : .22*Wear.y+.11*Paint.b;
float wet=saturate(.07+.68*streak+.62*pools+.19*drip+spray+.45*(.87-mask.x)
                   +bank*(1.-smoothstep(.036,.19,wick)));
float film=smoothstep(.44,.98,wet);
float cavity=saturate(.13+.87*mask.x)*saturate(.13+.87*visibility);
Occlusion=cavity;
Reflectance=lerp(.31,.44,wet);
SurfaceRoughness=clamp(lerp(.14+.77*mask.g-.19*crystal,.15+.17*grit+.14*(1.-mask.x),wet),.12,.95);

// Convert millimetres of relief into a surface gradient. The same joint
// catches the lantern on one lip and loses light on the other, even where
// the cut changes projection. Limit grazing silhouettes and subpixel detail.
float height=.006*thread-.011*groove+.015*crust*fluting+.002*fringe;
float3 across=cross(dpY,N);
float3 down=cross(N,dpX);
float det=dot(dpX,across);
float3 reliefGrad=(ddx(height)*across+ddy(height)*down)*sign(det)/max(1.e-8,abs(det));
reliefGrad*=rsqrt(max(1.,2.1*dot(reliefGrad,reliefGrad)));
slope=(slope-reliefGrad*close*(1.-scatter))*(1.-.32*film);
SurfaceNormal=normalize(N+slope-dot(slope,N)*N);
base*=lerp(1.,.55,wet)*(.39+.61*cavity);
return max(base,.002);
